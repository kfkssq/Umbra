"""PIE: configured attack damages through GAS, control interrupts it, aerial death lands."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DarkKnightRecovery'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
assert level.load_level('/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery')
state={'stage':'start','checks':[]};begin=time.monotonic();world=e=p=cc=None;stamp=0
lib=u.UmbraSkillEditorLibrary
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def hp(a):return lib.read_test_attribute(a,'Health')
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'combat-pie.json').write_text(json.dumps(state,indent=2))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,e,p,cc
 try:
  assert time.monotonic()-begin<100,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-begin<8:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   e=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0];cc=e.get_component_by_class(u.UmbraEnemyControlComponent)
   for n,v in [('Health',180.),('HealthRegen',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:lib.set_skill_test_attribute(p,n,v)
   p.set_actor_location(e.get_actor_location()+u.Vector(140,0,0),False,True)
   e.set_actor_rotation(u.Rotator(),False);e.set_editor_property('ai_behavior_enabled',True)
   state['start_hp']=hp(p);stage('attack');return
  t=now()-stamp
  if s=='attack':
   ai=e.mesh.get_anim_instance();m=ai.get_current_active_montage()
   if len(state.get('samples',[]))<int(t*4):
    state.setdefault('samples',[]).append(dict(t=t,montage=m.get_name() if m else None,position=ai.montage_get_position(m) if m else 0,hp=hp(p),enemyhp=hp(e),distance=(p.get_actor_location()-e.get_actor_location()).length(),movement=str(e.get_component_by_class(u.CharacterMovementComponent).movement_mode),controller=str(e.get_controller())))
  if s=='attack' and t>3.:
   check(hp(p)<state['start_hp'],'native knight attack settles damage through GAS')
   state['before_control_hp']=hp(p);cc.knockdown(.8);stage('controlled');return
  if s=='controlled' and t>2.:
   check(hp(p)==state['before_control_hp'],'control stops attack damage')
   check(cc.is_controlled(),'downed remains controlled');stage('recover');return
  if s=='recover' and t>5.:
   check(hp(p)<state['before_control_hp'],'attack resumes after get-up')
   e.set_editor_property('ai_behavior_enabled',False)
   cc.launch(u.Vector(0,0,850));stage('air');return
  if s=='air' and t>.4:
   state['death_z']=e.get_actor_location().z;lib.set_skill_test_attribute(e,'Health',0.);stage('death');return
  if s=='death' and t>2.:
   check(hp(e)<=0 and not cc.is_controlled(),'airborne death stays terminal')
   check(e.get_actor_location().z<state['death_z']-50,'airborne corpse reaches ground')
   check('MOVE_NONE' in str(e.get_component_by_class(u.CharacterMovementComponent).movement_mode),'dead grounded movement disabled');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)

