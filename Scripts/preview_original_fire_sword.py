"""Original pack fire preview. Unsaved camera only; original meshes/materials/FX untouched."""
import unreal as u,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitFireReview';out.mkdir(exist_ok=True)
e=u.get_editor_subsystem(u.UnrealEditorSubsystem);level=u.get_editor_subsystem(u.LevelEditorSubsystem)
target=u.Vector(-6486.802585,-1072.310452,178);cam=target+u.Vector(250,-280,45)
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,cam,u.MathLibrary.find_look_at_rotation(cam,target))
name=camera.get_name();started=time.monotonic();state={'camera':False,'shot':False};world=None
u.EditorPythonScripting.set_keep_python_script_alive(True);level.editor_request_begin_play()
def tick(dt):
 global world
 age=time.monotonic()-started
 if age>22:
  level.editor_request_end_play();u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
 if age>8 and level.is_in_play_in_editor() and not state['camera']:
  world=e.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
  c=next(x for x in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if x.get_name()==name)
  pc.set_view_target_with_blend(c,0.0);state['camera']=True
 if age>12 and state['camera'] and not state['shot']:
  u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/'OriginalFireSword.png').as_posix()+'" -nosuffix');state['shot']=True
handle=u.register_slate_post_tick_callback(tick)
