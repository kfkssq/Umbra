"""Rendered PIE: focus cast cancellation, movement, refresh, expiry and death cleanup."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'BattleFocusTrail';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','cases':[]};began=time.monotonic();world=player=None;then=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def tick(dt):
 global world,player,then
 try:
  assert time.monotonic()-began<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   lib.prepare_skill_test(world);lib.set_skill_test_attribute(player,'HealthRegen',0);lib.set_skill_test_attribute(player,'CriticalChance',0)
   state['materials']=[x.get_path_name() for x in player.mesh.get_materials()]
   assert lib.inject_skill_test_input(player,5),'focus input rejected';then=u.GameplayStatics.get_time_seconds(world);state['stage']='cancel';return
  if state['stage'] not in ['cancel','run']:return
  t=u.GameplayStatics.get_time_seconds(world)-then
  fx=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual)
  crit=lib.read_test_attribute(player,'CriticalChance')
  if state['stage']=='cancel':
   if t>.08 and not state.get('interrupted'):lib.interrupt_skill_test(player,False);state['interrupted']=True
   if t>1:
    assert len(fx)==0 and crit==0,'cancelled cast produced buff/visuals'
    state['cases'].append('cancel passed');assert lib.inject_skill_test_input(player,5),'focus input rejected';then=u.GameplayStatics.get_time_seconds(world);state['stage']='run'
   return
  if .6<t<.8 and not state.get('burst'):shot('activation');state['burst']=True
  if 1<t<2 and not state.get('active'):
   assert len(fx)==1 and abs(crit-.2)<.001,'buff/visual missing'
   assert len(fx[0].get_components_by_class(u.NiagaraComponent))>=4,'shoulder loops/trail missing'
   trails=[c for c in fx[0].get_components_by_class(u.NiagaraComponent) if c.get_name()=='FocusSwordTrail']
   assert len(trails)==1 and trails[0].get_asset()==u.load_asset('/Game/Skills/Greystone/FX/NS_BattleFocus_SwordTrail') and trails[0].is_active(),'trail not active'
   assert fx[0].get_component_by_class(u.StaticMeshComponent).get_editor_property('static_mesh'),'sword glow missing'
   state['active']=True;shot('active')
  if 1.2<t<1.8:lib.inject_movement_test_input(player,u.Vector2D(-1,0))
  if 2<t<2.4 and not state.get('refresh'):assert lib.inject_skill_test_input(player,5),'focus input rejected';state['refresh']=True
  if 3<t<3.5 and not state.get('moved'):
   assert len(fx)==1 and abs(crit-.2)<.001,'refresh stacked';state['moved']=True;shot('moving-refreshed')
  if 4<t<4.2 and not state.get('attack'):
   assert player.mesh.get_anim_instance().montage_play(u.load_asset('/Game/Skills/Greystone/DA_BreachSlash').montage,1.)>0,'swing montage failed';state['attack']=True
  for moment in [4.25,4.4,4.55,4.7,4.9]:
   key='swing-'+str(moment)
   if moment<t<moment+.15 and not state.get(key):shot(key);state[key]=True
  if 5.5<t<6 and not state.get('attack_stopped'):
   lib.interrupt_skill_test(player,False);state['attack_stopped']=True
  if 6.8<t<7.3 and not state.get('extended'):
   assert len(fx)==1 and abs(crit-.2)<.001,'refresh did not extend';state['extended']=True
  if 9<t<10 and not state.get('expired'):
   assert len(fx)==0 and crit==0,'expiry leaked';state['expired']=True;shot('expired');state['cases'].append('movement refresh expiry passed');assert lib.inject_skill_test_input(player,5),'focus input rejected'
  if 10.5<t<11 and not state.get('killed'):
   assert len(fx)==1 and crit>.19;lib.set_skill_test_attribute(player,'Health',0);state['killed']=True
  if t>11.5:
   assert state.get('extended') and state.get('killed'),'missed phase'
   assert len(fx)==0 and crit==0,'death leaked'
   assert state['materials']==[x.get_path_name() for x in player.mesh.get_materials()],'base materials changed'
   state['cases'].append('death and original materials passed');finish()
 except Exception as e:finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
