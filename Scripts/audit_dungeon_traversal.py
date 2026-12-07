"""Read-only PIE diagnosis at real dungeon locations. No saves, no balance changes."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonTraversal';out.mkdir(exist_ok=True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
data=json.loads((out.parent/'CutawaySample/baseline.json').read_text())['samples']
leap=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');recovery=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
start=time.monotonic();stamp=start;state='load';index=0;busy=False;r={'points':[]}
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic()
def finish(error=''):
 r['error']=error;(out/'audit.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if error:u.log_error(error)
 if L.is_in_play_in_editor():L.editor_request_end_play()
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,pawn,index
 if busy:return
 busy=True
 try:
  assert time.monotonic()-start<240,state
  t=time.monotonic()-stamp
  if state=='load':
   assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main');stage('wait');return
  if state=='wait' and t>3:L.editor_request_begin_play();stage('pie');return
  if state=='pie' and t>10:
   pawn=u.GameplayStatics.get_player_character(E.get_game_world(),0);assert pawn
   r['class']=pawn.get_class().get_path_name();r['sky_height']=recovery.recovery_sky_height
   stage('place');return
  if state=='place':
   pawn.set_actor_location(u.Vector(*data[index]['position']),False,True)
   pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
   stage('inspect');return
  if state=='inspect' and t>1:
   p=pawn.get_actor_location();h=pawn.capsule_component.get_scaled_capsule_half_height()
   row=dict(position=[p.x,p.y,p.z],probes=[])
   for dx,dy in [(0,150),(0,350),(150,0),(-150,0),(0,-200)]:
    row['probes'].append(u.UmbraDungeonTraversalTestLibrary.inspect_traversal(pawn,leap,recovery,p+u.Vector(dx,dy,-h)))
   r['points'].append(row);index+=1
   if index<len(data):stage('place');return
   finish()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
