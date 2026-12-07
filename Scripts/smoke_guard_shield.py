"""Rendered PIE verification of slot 4 movement, animation, shield refresh/expiry."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'GuardShield';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_Guard');state={'stage':'start'};began=time.monotonic();world=player=None;then=0;start=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def tick(dt):
 global world,player,then,start
 try:
  assert time.monotonic()-began<150,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   lib.prepare_skill_test(world);lib.set_skill_test_attribute(player,'Resource',100);lib.set_skill_test_attribute(player,'HealthRegen',0)
   start=player.get_actor_location();state['capacity']=lib.read_test_attribute(player,'MaxHealth')*.3
   assert lib.inject_skill_test_input(player,3);then=u.GameplayStatics.get_time_seconds(world);state['stage']='run';return
  if state['stage']!='run':return
  t=u.GameplayStatics.get_time_seconds(world)-then
  shield=lib.read_test_attribute(player,'Shield');fx=lib.count_storm_particles(player,d.active_effect)
  if t<.6:
   assert lib.inject_movement_test_input(player,u.Vector2D(-1,0))
  if .3<t<.6 and not state.get('raised'):
   state['raised']=True;state['moving_during_cast']=player.get_actor_location().distance(start)>10;state['shield_at_cast']=shield;state['fx_at_cast']=fx;shot('raised-moving')
  if 1.1<t<2 and not state.get('lowered'):
   state['particle_components']=[dict(template=str(c.template),scale=str(c.get_world_scale()),location=str(c.get_world_location()),bounds=str(u.SystemLibrary.get_component_bounds(c))) for c in player.get_components_by_class(u.ParticleSystemComponent)];state['lowered']=True;state['montage_finished']=not player.mesh.get_anim_instance().montage_is_playing(d.montage)
   state['distance']=player.get_actor_location().distance(start);state['shield_after_cast']=shield;shot('shield-standing')
   assert state['montage_finished'],'cast animation still playing';assert state['moving_during_cast'] and state['distance']>30,'movement locked'
   assert abs(shield-state['capacity'])<.01 and fx>0,'shield did not persist after montage'
  if 2.2<t<3 and not state.get('recast'):
   assert lib.inject_skill_test_input(player,3);state['recast']=t
  if 5.4<t<6 and not state.get('refresh_verified'):
   assert abs(shield-state['capacity'])<.01 and fx>0,'refresh did not replace previous timer';state['refresh_verified']=True
  if t>8:
   assert state.get('refresh_verified'),'missed refresh check';assert shield==0 and fx==0,'shield not removed on expiry';finish()
 except Exception as e:finish(str(e))
cb=u.register_slate_post_tick_callback(tick)
