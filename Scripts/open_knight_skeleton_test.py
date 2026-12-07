"""Open the saved prototype formations for manual testing without changing assets."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not level.is_in_play_in_editor()
assert level.load_level('/Game/Maps/L_Prototype')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
formations=[a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Formation_')]
assert len(formations)==36 and all(not a.get_editor_property('ai_behavior_enabled') for a in formations)
eye=u.Vector(4500,-4700,5000);focus=u.Vector(0,100,0)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(eye,u.MathLibrary.find_look_at_rotation(eye,focus))
actors.clear_actor_selection_set()
(Path(u.Paths.project_saved_dir())/'KnightSkeleton/opened.json').write_text(json.dumps({'map':'/Game/Maps/L_Prototype','actors':len(formations),'all_ai_disabled':True,'result':'passed'},indent=2))
u.log('KNIGHT_SKELETON_TEST_READY: 36 passive formation enemies')
