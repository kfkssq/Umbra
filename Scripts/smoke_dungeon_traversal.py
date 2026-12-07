"""Real dungeon inputs and temporary step/wall fixtures; never saves map/assets."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonTraversal'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem);lib=u.UmbraSkillEditorLibrary
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'cases':[]};state='load';stamp=began=time.monotonic();busy=False;world=pawn=aim=None;fixtures=[]
cases=['leap_cave','recovery_cave','recovery_cancel','dash_cave','dash_step20','dash_step35','walk_step35','dash_wall','dash_pit','leap_outdoor','recovery_outdoor']
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic()
def vec(p):return [p.x,p.y,p.z]
def key(name):
 k=u.Key();k.import_text(name);lib.inject_target_pointer(pawn,k,True);lib.inject_target_pointer(pawn,k,False)
def finish(error=''):
 error=error or '\n'.join(c['name']+': '+c['error'] for c in r['cases'] if c.get('error'))
 r['error']=error
 (out/'smoke.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if error:u.log_error(error)
 if L.is_in_play_in_editor():L.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def box(pos,scale):
 a=lib.spawn_skill_test_wall(pawn);a.set_actor_scale3d(u.Vector(*scale));a.set_actor_location(u.Vector(*pos),False,True);fixtures.append(a);return a
def tick(dt):
 global busy,pawn,world,aim,case,start,target,slot,dash_distance
 if busy:return
 busy=True
 try:
  assert time.monotonic()-began<360,state
  t=time.monotonic()-stamp
  if state=='load':
   assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main');stage('warm');return
  if state=='warm' and t>3:L.editor_request_begin_play();stage('pie');return
  if state=='pie' and t>10:
   world=E.get_game_world();pawn=u.GameplayStatics.get_player_character(world,0);assert pawn
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   dash_distance=pawn.player_state.initial_skill_slots[7].definition.dash_distance
   r['dash_distance']=dash_distance
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   stage('next');return
  if state=='next':
   if not cases:finish();return
   for a in fixtures:a.destroy_actor()
   fixtures.clear();name=cases.pop(0);case={'name':name};r['cases'].append(case)
   aim.set_component_tick_enabled(False)
   lib.set_skill_test_attribute(pawn,'HealthRegen',0);lib.set_skill_test_attribute(pawn,'Health',40)
   pawn.character_movement.stop_movement_immediately();pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
   p=u.Vector(-33412,-28178,-2137.486)
   if name=='dash_cave':p=u.Vector(-33006.492,-26999.410,-2112.5)
   if 'step' in name or 'outdoor' in name or name in ['dash_wall','dash_pit']:
    p=u.Vector(100000,100000,90)
    box((100000,100000,-50),(20,20,1))
    if name=='dash_pit':fixtures[-1].set_actor_scale3d(u.Vector(20,dash_distance/100,1))
    elif name=='dash_wall':box((100000,100000+dash_distance*.6,100),(5,.2,2))
    elif 'step' in name:
     h=20 if name=='dash_step20' else 35
     box((100000,100000+dash_distance*.5,h/2),(5,.3,h/100))
   pawn.set_actor_location(p,False,True);pawn.set_actor_rotation(u.Rotator(pitch=0,yaw=90,roll=0),True);stage('settle');return
  if state=='settle' and t>1:
   start=pawn.get_actor_location();target=start+u.Vector(0,150,-88);case['start']=vec(start)
   case['camera_start']=vec(pawn.get_component_by_class(u.CameraComponent).get_world_location())
   if case['name'].startswith('walk'):stage('walk');return
   slot=2 if case['name'].startswith('leap') else (4 if case['name'].startswith('recovery') else 7)
   if slot==7:
    assert lib.inject_lab_ground_click(pawn,start+u.Vector(0,100,-88),False)
    case['planned']=vec(u.UmbraDungeonTraversalTestLibrary.resolve_dash_test_end(pawn,u.Vector(0,1,0),dash_distance))
    stage('dash_aim');return
   assert lib.inject_skill_test_input(pawn,slot),'input rejected'
   stage('input');return
  if state=='dash_aim':
   lib.inject_lab_ground_click(pawn,start+u.Vector(0,100,-88),False)
   if t<.2:return
   assert lib.inject_skill_test_input(pawn,7),'dash input rejected';stage('input');return
  if state=='input':
   if slot==7:lib.inject_lab_ground_click(pawn,start+u.Vector(0,100,-88),False)
   if t<.12:return
   lib.inject_skill_test_input(pawn,slot,False)
   if slot==7:stage('dash');return
   if not aim.is_targeting():assert t<7,'aim never opened';return
   case['ascent']=pawn.get_actor_location().z-start.z
   if slot==4:
    case['camera_aim']=vec(pawn.get_component_by_class(u.CameraComponent).get_world_location())
    assert abs(case['camera_aim'][2]-case['camera_start'][2])<5,'camera followed ascent'
    if 'outdoor' in case['name']:
     expected_height=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery').recovery_sky_height
     assert abs(case['ascent']-expected_height)<5,'outdoor authored height changed'
   assert aim.update_target_location(target),str(aim.target_status)
   target=aim.aim_location;case['target']=vec(target)
   # Automated world-point tests bypass desktop mouse/UI position, but use the real confirmation RPC.
   if case['name']=='recovery_cancel':aim.cancel_targeting()
   else:aim.confirm_targeting()
   assert not aim.is_targeting(),'confirm failed: '+str(aim.target_status);stage('land');return
  if state=='land':
   case.setdefault('flight',[]).append([t,*vec(pawn.get_actor_location())])
   if t<4:return
   p=pawn.get_actor_location();case['end']=vec(p);case['health']=lib.read_test_attribute(pawn,'Health')
   expected=start if case['name']=='recovery_cancel' else target+u.Vector(0,0,88)
   assert (p-expected).length()<15,'landing mismatch '+str(p)
   assert not pawn.mesh.get_editor_property('hidden_in_game'),'still hidden'
   if case['name'] in ['recovery_cave','recovery_outdoor']:assert case['health']>40,'no recovery heal'
   if case['name']=='recovery_cancel':assert case['health']==40,'cancel healed'
   case['passed']=True;stage('next');return
  if state=='walk':
   pawn.add_movement_input(u.Vector(0,1,0),1,False)
   if t<1.5:return
   pawn.character_movement.stop_movement_immediately();case['end']=vec(pawn.get_actor_location())
   assert pawn.get_actor_location().y-start.y>350,'walk failed step'
   case['passed']=True;stage('next');return
  if state=='dash' and t>1:
   p=pawn.get_actor_location();case['end']=vec(p);case['distance']=(p-start).length()
   if case['name'] in ['dash_wall','dash_pit']:assert case['distance']<dash_distance*.65,'unsafe obstacle traversal'
   else:assert p.y-start.y>dash_distance*.8,'dash obstructed'
   assert p.z>start.z-60,'fell through floor'
   case['passed']=True;stage('next');return
 except Exception:
  error=traceback.format_exc()
  if state in ['settle','input','land','dash','walk'] and time.monotonic()-began<350:
   case['error']=error;lib.interrupt_skill_test(pawn,False);aim.cancel_targeting();stage('next')
  else:finish(error)
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
