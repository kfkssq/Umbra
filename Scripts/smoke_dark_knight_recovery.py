"""Rendered PIE regression for the opt-in Dark Knight control lifecycle."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DarkKnightRecovery'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
assert level.load_level('/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery')
u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector(820,-500,320))
wall=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.StaticMeshActor,u.Vector(1100,0,100))
wall.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE);wall.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'));wall.set_actor_scale3d(u.Vector(1,4,2));wall.set_actor_label('RecoveryWall')
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'stage':'start','checks':[],'phases':[]};begin=time.monotonic();world=e=cc=anim=move=None;stamp=0;origin=None

def check(v,s):
 assert v,s
 state['checks'].append(s)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,e,cc,anim,move,origin
 try:
  assert time.monotonic()-begin<160,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-begin<8:return
   world=editor.get_game_world();enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   if not enemies:return
   e=enemies[0];cc=e.get_component_by_class(u.UmbraEnemyControlComponent);move=e.get_component_by_class(u.CharacterMovementComponent);anim=e.mesh.get_anim_instance();origin=e.get_actor_location()
   check(isinstance(anim,u.UmbraEnemyRecoveryAnimInstance),'recovery animation instance active')
   u.UmbraSkillEditorLibrary.set_skill_test_attribute(e,'MaxHealth',10000.);u.UmbraSkillEditorLibrary.set_skill_test_attribute(e,'Health',10000.)
   camera=u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor)[0]
   camera.set_actor_rotation(u.MathLibrary.find_look_at_rotation(camera.get_actor_location(),origin),False)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(camera,0.)
   stage('idle');return
  t=now()-stamp;phase=str(cc.state).split('.')[-1]
  if not state['phases'] or state['phases'][-1]['phase']!=phase:state['phases'].append(dict(phase=phase,t=now(),z=e.get_actor_location().z))
  if s=='idle' and t>2.:
   shot('idle');cc.knockdown(.8);check('FALLING_DOWN' in str(cc.state),'knockdown starts');stage('down');return
  if s=='down':
   if 'DOWNED' in phase and not state.get('downshot'):
    shot('downed');state['downshot']=True;check(anim.get_editor_property('control_pose'),'control pose overrides locomotion')
    state['down_head_z']=e.mesh.get_socket_location('head').z
    cc.knockdown(5.);check('DOWNED' in str(cc.state),'repeated knockdown does not reset recovery')
   if 'GETTING_UP' in phase and anim.get_editor_property('control_time')>1.3 and not state.get('upshot'):shot('getup');state['upshot']=True
   if t>5.5:
    check(not cc.is_controlled(),'knockdown hold get-up completes');check(move.is_moving_on_ground(),'walking restored')
    check(e.mesh.get_socket_location('head').z>state['down_head_z']+50,'animated head rises from prone')
    cc.knockback(u.Vector(600,0,0));stage('back');return
  if s=='back' and t>.8:
   check(not cc.is_controlled(),'knockback releases');check(e.get_actor_location().x>origin.x+30,'knockback sweeps actual capsule')
   obstacle=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label()=='RecoveryWall'][0]
   state['wall_start']=e.get_actor_location().x
   obstacle.set_actor_location(e.get_actor_location()+u.Vector(140,0,10),False,True)
   cc.knockback(u.Vector(650,0,0));stage('wallback');return
  if s=='wallback' and t>.8:
   check(e.get_actor_location().x-state['wall_start']<65,'swept knockback stops at wall')
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor):
    if a.get_actor_label()=='RecoveryWall':a.destroy_actor()
   cc.launch(u.Vector(100,0,850));stage('air');return
  if s=='air':
   if t>.3 and not state.get('airshot'):
    shot('airborne');state['airshot']=True;check(e.get_actor_location().z>origin.z+80,'launch gains height');cc.launch(u.Vector(0,0,1400));check('AIRBORNE' in phase,'repeat launch remains same phase')
   if 'LANDING' in phase:state['landed']=True
   if t>7.5:
    check(state.get('landed',False),'real landing enters landing phase');check(not cc.is_controlled(),'airborne landing downed get-up completes')
    cc.knockdown(.8);stage('freezewait');return
  if s=='freezewait' and 'DOWNED' in phase:
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))')
   u.AbilitySystemLibrary.add_loose_gameplay_tags(e,tags)
   state['frozen_pose']=anim.get_editor_property('control_time');stage('frozen');return
  if s=='frozen' and t>1.2:
   check('DOWNED' in phase,'freeze pauses recovery beyond hold duration')
   check(e.mesh.get_editor_property('pause_anims'),'freeze pauses mesh')
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))')
   u.AbilitySystemLibrary.remove_loose_gameplay_tags(e,tags)
   stage('thaw');return
  if s=='thaw' and t>4.:
   check(not cc.is_controlled(),'thaw resumes and completes recovery')
   move.set_editor_property('gravity_scale',.1);cc.launch(u.Vector(0,0,850));stage('longair');return
  if s=='longair' and t>4.5:
   check('AIRBORNE' in phase and move.is_falling(),'long flight never times out into walking')
   move.set_editor_property('gravity_scale',4.);stage('longland');return
  if s=='longland' and t>7.:
   check(not cc.is_controlled(),'long flight eventually recovers after landing')
   move.set_editor_property('gravity_scale',1.);cc.knockdown(.5);stage('deathwait');return
  if s=='deathwait' and 'DOWNED' in phase:
   u.UmbraSkillEditorLibrary.set_skill_test_attribute(e,'Health',0.);stage('death');return
  if s=='death' and t>.8:
   check(not cc.is_controlled(),'death clears control');check(e.mesh.get_editor_property('pause_anims'),'prone death stays in prone pose');shot('death');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)




