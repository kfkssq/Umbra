import unreal as u,time,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GroundCrack';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};start_time=time.monotonic();world=player=aim=None;stamp=0;origin=None;cd=0
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_GroundCrack');definition=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');old=u.load_asset('/Game/ParagonGreystone/FX/Particles/Greystone/Abilities/LeapAOE/FX/P_Greystone_LeapAOE_GroundSmash')
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(b,n):
 assert b,n
 state['checks'].append(n)
def stage(n):
 global stamp
 state['stage']=n;stamp=u.GameplayStatics.get_time_seconds(world)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,origin,cd
 try:
  assert time.monotonic()-start_time<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-start_time>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   lib.prepare_skill_test(world);lib.set_skill_test_attribute(player,'Resource',0.);origin=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   check(definition.strike_visual_class==bp.generated_class(),'saved requested Blueprint');check(not definition.strike_effect and not definition.strike_niagara,'old VFX removed');check(player.mesh.does_socket_exist('FX_Sword_Top'),'actual sword socket exists')
   lib.inject_skill_test_input(player,2);stage('aim');return
  t=u.GameplayStatics.get_time_seconds(world)-stamp;actors=u.GameplayStatics.get_all_actors_of_class(world,bp.generated_class())
  if state['stage']=='aim' and t>.3:
   check(aim.update_target_location(origin+u.Vector(350,0,-96)),'landing valid');state['selected_ground_z']=aim.aim_location.z;aim.confirm_targeting();check(not aim.is_targeting(),'confirmed');stage('flight');return
  if state['stage']=='flight':
   if actors:
    check(len(actors)==1,'one impact Blueprint');p=actors[0].get_actor_location();sword=player.mesh.get_socket_location('FX_Sword_Top');body=player.get_actor_location()
    state.update(effect=[p.x,p.y,p.z],sword=[sword.x,sword.y,sword.z],body=[body.x,body.y,body.z])
    check(abs(p.z-state['selected_ground_z'])<3,'effect on ground not capsule center');check(math.hypot(p.x-sword.x,p.y-sword.y)<60,'effect follows sword horizontal contact');check(not actors[0].get_actor_enable_collision(),'cosmetic collision disabled')
    check(lib.count_storm_hit_particles_near(player,old,5000)==0,'no original impact particles');stage('impact');return
   check(t<3,'impact spawned after landing');return
  if state['stage']=='impact' and t>.35:
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'impact.png').as_posix()+'" -nosuffix');stage('cleanup');return
  if state['stage']=='cleanup' and t>8.2:
   check(not actors,'impact cleaned up');check(lib.read_test_attribute(player,'Resource')==0,'zero cost');lib.prepare_skill_test(world);lib.inject_skill_test_input(player,2);stage('cancel_aim');return
  if state['stage']=='cancel_aim' and t>.3:
   p=player.get_actor_location();check(aim.update_target_location(p+u.Vector(350,0,-96)),'cancel case valid');aim.confirm_targeting();stage('interrupt');return
  if state['stage']=='interrupt' and t>.3:lib.interrupt_skill_test(player,True);stage('cancelled');return
  if state['stage']=='cancelled' and t>2:
   check(not actors,'interruption emits no ground crack');finish()
 except Exception as e:u.log_error('GROUND_CRACK_TEST_FAILED '+repr(e));finish(repr(e))
callback=u.register_slate_post_tick_callback(tick)
