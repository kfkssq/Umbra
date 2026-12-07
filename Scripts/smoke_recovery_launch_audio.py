"""Real slot 5 input, post-ascent aim, pointer confirmation, far/elevated landings and cancellation. No asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryLaunchAudio';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');impact=d.strike_visual_class
state=dict(stage='start',checks=[],cases=[]);began=time.monotonic();world=player=aim=target=camera=None
start=point=None;stamp=0.;cd=0;case=None;props=[]
cases=['near','cancel_pull','cancel_right','cancel_fall']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def check(v,s):
 assert v,s
 state['checks'].append(s)
def mouse(name):
 k=u.Key();k.import_text(name)
 check(lib.inject_target_pointer(player,k,True),'press '+name)
 lib.inject_target_pointer(player,k,False)
def shot(s):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(s+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,target,camera,start,point,cd,case
 try:
  assert time.monotonic()-began<300,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   camera=player.get_component_by_class(u.CameraComponent);start=player.get_actor_location()
   check(d.recovery_aim_after_ascent and d.resource_cost==0 and bool(d.target_indicator_material),'saved targeting defaults')
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   if u.GameplayStatics.get_all_actors_of_class(world,impact):return
   for a in props:a.destroy_actor()
   props.clear();name=cases.pop(0)
   player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   for k,v in [('Health',40.),('HealthRegen',0.),('Resource',0.)]:lib.set_skill_test_attribute(player,k,v)
   half=player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height()
   point=start+u.Vector(300,0,-half)
   if name=='far_elevated':
    point=start+u.Vector(10000,0,1500-half)
    floor=lib.spawn_skill_test_wall(player);props.append(floor)
    floor.set_actor_scale3d(u.Vector(20,20,1));floor.set_actor_location(point-u.Vector(0,0,50),False,True)
   if name=='blocked':
    wall=lib.spawn_skill_test_wall(player);props.append(wall)
    wall.set_actor_scale3d(u.Vector(3,3,1));wall.set_actor_location(point+u.Vector(0,0,700),False,True)
   if name=='no_floor':point=start+u.Vector(100000,0,5000)
   target.set_actor_location(point+u.Vector(90,0,half),False,True)
   case=dict(name=name,ground=[point.x,point.y,point.z],materials=[x.get_path_name() for x in player.mesh.get_materials()],camera=[camera.get_world_location().x,camera.get_world_location().y,camera.get_world_location().z])
   state['cases'].append(case);aim.set_component_tick_enabled(True)
   stage('settle');return
  if state['stage']=='settle':
   if now()-stamp<.5:return
   check(lib.inject_skill_test_input(player,4),case['name']+' slot5');check(not aim.is_targeting(),case['name']+' no pre-cast target');stage('ascent');return
  if state['stage']=='ascent':
   launch_count=lib.count_skill_test_sound(player,d.recovery_launch_sound)
   elapsed=now()-stamp
   if elapsed<d.recovery_pull_duration-d.recovery_launch_audio_lead_time: assert launch_count==0,'launch before configured lead'
   if launch_count and 'launch_started' not in case: case['launch_started']=elapsed
   if d.recovery_pull_duration-d.recovery_launch_audio_lead_time+.15<elapsed<d.recovery_pull_duration-d.recovery_launch_audio_lead_time+.5: assert launch_count==1,'missing launch at configured lead'
   if case['name']=='cancel_pull' and elapsed>.3:
    lib.interrupt_skill_test(player,True);stage('cancelled');return
   if .1<now()-stamp<.7: assert lib.count_skill_test_sound(player,d.cast_sound)==1,'wind missing during pull'
   wind_count=lib.count_skill_test_sound(player,d.cast_sound)
   if wind_count: case['wind_last_playing_seconds']=now()-stamp
   elif 'wind_last_playing_seconds' in case and 'wind_stopped_seconds' not in case: case['wind_stopped_seconds']=now()-stamp
   if now()-stamp>1.5: assert wind_count==0,'wind continues past completion tolerance'
   assert lib.count_skill_test_sound(player,d.resolve_voice)==0,'roar before landing confirmation'
   assert lib.count_skill_test_sound(player,d.recovery_landing_voice)==0,'second roar before landing'
   assert lib.count_skill_test_sound(player,d.strike_sound)==0,'rock boom before landing'
   if not aim.is_targeting():
    assert now()-stamp<5,'post-ascent preview missing'
    return
   check(player.mesh.get_editor_property('hidden_in_game'),'hidden during selection')
   check(player.get_actor_location().z>start.z+2000,'actually ascended')
   check(abs(camera.get_world_location().z-case['camera'][2])<5,'camera remains at ground')
   check(lib.read_test_attribute(player,'Health')==40 and lib.read_test_attribute(target,'Health')==10000,'no early heal or damage')
   check(not u.GameplayStatics.get_all_actors_of_class(world,impact),'no early impact')
   # Freeze cursor updates after evaluating a specific world point, as in the existing aim regression suite.
   aim.set_component_tick_enabled(False)
   valid=aim.update_target_location(point);case['valid']=valid;case['status']=str(aim.target_status)
   check(valid==(case['name'] not in ['blocked','no_floor']),case['name']+' surface/path validation '+case['status'])
   if valid:
    point=aim.aim_location;case['ground']=[point.x,point.y,point.z]
    if case['name']=='near':shot('near-preview')
   else:aim.confirm_targeting();check(aim.is_targeting(),'invalid confirmation keeps aiming')
   stage('hold');return
  if state['stage']=='hold':
   check('launch_started' in case,'launch observed')
   if now()-stamp<1.5:return
   check(lib.count_skill_test_sound(player,d.cast_sound)==0,'no wind while selecting')
   check(aim.is_targeting() and player.mesh.get_editor_property('hidden_in_game'),'waits for confirmation')
   check(lib.read_test_attribute(player,'Health')==40,'no heal while waiting')
   check(lib.count_skill_test_sound(player,d.resolve_voice)==0,'no roar while selecting')
   check(lib.count_skill_test_sound(player,d.strike_sound)==0,'no impact while selecting')
   n=case['name']
   if n in ['cancel_right','blocked','no_floor']:mouse('RightMouseButton');stage('cancelled');return
   if n=='cancel_escape':mouse('Escape');stage('cancelled');return
   if n=='interrupt':lib.interrupt_skill_test(player,True);stage('cancelled');return
   mouse('LeftMouseButton');check(not aim.is_targeting(),'confirm closes preview')
   check(lib.count_skill_test_sound(player,d.resolve_voice)==1,'one roar at accepted landing confirmation')
   check(player.get_actor_location().z>point.z+2000,'descent starts above selected point')
   check(abs(player.get_actor_location().x-point.x)<5,'descent centered on selected point')
   stage('fall');return
  if state['stage']=='fall':
   if case['name']=='cancel_fall' and now()-stamp>.2:lib.interrupt_skill_test(player,True);stage('cancelled');return
   hp=lib.read_test_attribute(player,'Health')
   if hp<=40:
    assert lib.count_skill_test_sound(player,d.recovery_landing_voice)==0,'second roar during descent'
    assert lib.count_skill_test_sound(player,d.strike_sound)==0,'final boom during descent'
    assert now()-stamp<3,'landing missing'
    assert not u.GameplayStatics.get_all_actors_of_class(world,impact),'impact before landing'
    return
   foot=player.get_actor_location()-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
   check((foot-point).length()<12,'actual contact matches preview')
   case['contact_seconds']=now()-stamp
   check(abs(case['contact_seconds']-d.resolve_voice.duration)<.12,'contact matches first roar length')
   check(lib.count_skill_test_sound(player,d.recovery_landing_voice)==1,'second roar begins on actual contact')
   check(lib.count_skill_test_sound(player,d.strike_sound)==1,'one final boom on contact and visual frame')
   case['impact_same_frame']=True
   check(lib.read_test_attribute(target,'Health')<10000,'selected area damage')
   fx=u.GameplayStatics.get_all_actors_of_class(world,impact)
   check(len(fx)==1 and (fx[0].get_actor_location()-point).length()<12,'one LavaImpactHeavy at selected ground')
   check(abs(camera.get_world_location().z-case['camera'][2]-(point.z-(start.z-player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())))<10,'camera moved to landing ground elevation')
   shot(case['name']+'-land');stage('landed');return
  if state['stage'] in ['cancelled','landed']:
   if case['name']=='cancel_pull': assert lib.count_skill_test_sound(player,d.recovery_launch_sound)==0,'delayed launch after cancellation'
   if now()-stamp<5.:return
   cancelled=state['stage']=='cancelled'
   check(lib.count_skill_test_sound(player,d.recovery_launch_sound)==0,'launch cleaned up')
   if case['name']=='cancel_pull': check('launch_started' not in case,'cancel during pull suppresses launch')
   check(not aim.is_targeting() and not player.mesh.get_editor_property('hidden_in_game'),'aim and visibility cleanup')
   check([x.get_path_name() for x in player.mesh.get_materials()]==case['materials'],'original materials restored')
   check('BLOCK' in str(player.get_component_by_class(u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)).upper(),'pawn collision restored')
   check(lib.read_test_attribute(player,'Resource')==0,'zero resource cost')
   if cancelled:
    check(lib.count_skill_test_sound(player,d.resolve_voice)==0,'cancel leaves no roar playing')
    check(lib.count_skill_test_sound(player,d.recovery_landing_voice)==0,'cancel never plays second roar')
    # Audio smoke tests do not assert the separate cancellation movement contract.
    check(lib.read_test_attribute(player,'Health')==40 and lib.read_test_attribute(target,'Health')==10000,'cancel produces no heal or damage')
    check(not u.GameplayStatics.get_all_actors_of_class(world,impact),'cancel produces no landing effect')
   check(lib.count_skill_test_sound(player,d.strike_sound)==0,'rock impact cleaned up')
   case['result']='passed';stage('next')
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)







