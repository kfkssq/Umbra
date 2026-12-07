"""Read-only real movement through room entrances; records failed crossings and blocking geometry."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonTraversal'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem);T=u.UmbraDungeonTraversalTestLibrary
leap=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');recovery=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
r={'doors':[]};state='load';stamp=began=time.monotonic();busy=False
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic()
def vec(p):return [p.x,p.y,p.z]
def finish(error=''):
 r['error']=error;(out/'door_walk.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if L.is_in_play_in_editor():L.editor_request_end_play()
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,pawn,doors,row,direction,start,goal
 if busy:return
 busy=True
 try:
  assert time.monotonic()-began<300,state
  t=time.monotonic()-stamp
  if state=='load':
   assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
   for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if 'MetalFence' in a.get_class().get_name():
     path=a.get_class().get_path_name().removesuffix('_C')
     (out/'fence_blueprint.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(u.load_asset(path)),encoding='utf8');break
   stage('warm');return
  if state=='warm' and t>3:L.editor_request_begin_play();stage('pie');return
  if state=='pie' and t>10:
   pawn=u.GameplayStatics.get_player_character(E.get_game_world(),0);assert pawn
   presentation=u.GameplayStatics.get_player_controller(E.get_game_world(),0).get_component_by_class(u.UmbraCameraPresentationComponent)
   if presentation:presentation.set_component_tick_enabled(False)
   boom=pawn.get_component_by_class(u.SpringArmComponent)
   boom.target_arm_length=400
   doors=[d for d in json.loads((out/'doors.json').read_text()) if any(n in d['mesh'] for n in ['/SM_TombWall_02_Entry_01.','/SM_MainGate_Entry_01.'])]
   stage('next');return
  if state=='next':
   if not doors:finish();return
   d=doors.pop(0);row={'actor':d['actor'],'component':d['path'],'origin':d['origin'],'crossing_distance':350+min(d['extent'][:2])+44};r['doors'].append(row)
   direction=u.Vector(1,0,0) if d['extent'][0]<d['extent'][1] else u.Vector(0,1,0)
   center=u.Vector(*d['origin']);center.z=d['origin'][2]-d['extent'][2]+250
   start=T.find_traversal_floor(pawn,center-direction*350);goal=T.find_traversal_floor(pawn,center+direction*350)
   if start is None or goal is None:row['skip']='no walkable approach';return
   row['start']=vec(start);row['goal']=vec(goal)
   pawn.character_movement.stop_movement_immediately();pawn.set_actor_location(start,False,True)
   boom=pawn.get_component_by_class(u.SpringArmComponent)
   boom.set_world_rotation(u.Rotator(pitch=-5,yaw=0 if direction.x else 90,roll=0),False,True)
   pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING);stage('settle');return
  if state=='settle' and t>.5:
   row['settled']=vec(pawn.get_actor_location());stage('walk');return
  if state=='walk':
   pawn.add_movement_input(direction,1,False)
   p=pawn.get_actor_location();distance=u.MathLibrary.dot_vector_vector(p-start,direction)
   if t<2.0 and distance<700:return
   pawn.character_movement.stop_movement_immediately();row['end']=vec(p);row['distance']=distance;row['passed']=distance>row['crossing_distance']
   row['diagnostic']=T.inspect_traversal(pawn,leap,recovery,p+direction*150-u.Vector(0,0,88))
   stage('capture');return
  if state=='capture' and t>.5:
   u.SystemLibrary.execute_console_command(E.get_game_world(),'Shot SHOWUI filename="'+(out/(row['actor']+'.png')).as_posix()+'" -nosuffix')
   stage('captured');return
  if state=='captured' and t>.3:stage('next');return
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
