"""PIE: slot 3 damages multiple victims, with exactly one critical accent per impact."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CriticalDedupe';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
D=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');state=dict(stage='start',cases=[]);began=time.monotonic();world=player=aim=None;stamp=0;targets=[];cd=0;start=None;case=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
 global stamp
 state['stage']=s;stamp=u.GameplayStatics.get_time_seconds(world)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2));u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,targets,cd,start,case
 try:
  assert time.monotonic()-began<150,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');stage('next');return
  now=u.GameplayStatics.get_time_seconds(world);t=now-stamp
  if state['stage']=='next':
   if len(state['cases'])==2:finish();return
   player.set_actor_location(start,False,True);target=L.prepare_skill_test(world);L.set_skill_test_attribute(player,'CriticalChance',1.)
   targets=list(u.GameplayStatics.get_all_actors_of_class(world,target.get_class()))[:3];assert len(targets)==3
   player.set_actor_rotation(u.Rotator(0,0,0),True)
   case=dict(start=now,hp_before=[],targets=[a.get_name() for a in targets]);state['cases'].append(case)
   assert L.inject_skill_test_input(player,2);stage('aim');return
  if state['stage']=='aim' and t>.3:
   aim.set_component_tick_enabled(False);assert aim.update_target_location(start+u.Vector(350,0,-96))
   ground=aim.aim_location;center=ground+u.Vector(D.leap_contact_offset.x,D.leap_contact_offset.y,0)
   for i,a in enumerate(targets):
    a.get_component_by_class(u.CapsuleComponent).set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_IGNORE)
    a.set_actor_location(center+u.Vector(0,(i-1)*60,start.z-ground.z),False,True)
    L.set_skill_test_attribute(a,'Health',100);L.set_skill_test_attribute(a,'HealthRegen',0);case['hp_before'].append(L.read_test_attribute(a,'Health'))
   k=u.Key();k.import_text('LeftMouseButton');assert L.inject_target_pointer(player,k,True);L.inject_target_pointer(player,k,False);stage('impact');return
  if state['stage']=='impact' and t>4:
   case.update(end=now,hp_after=[L.read_test_attribute(a,'Health') for a in targets]);assert all(b>a for b,a in zip(case['hp_before'],case['hp_after'])),case
   aim.set_component_tick_enabled(True);stage('next')
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
