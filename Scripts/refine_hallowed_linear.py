"""Open the two source end-wall layers identified by the connection audit."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
changed=[]
for a in actors.get_all_level_actors():
    if a.get_name() in ['Cube19_86','Cube19_50']:
        a.set_actor_hidden_in_game(True);a.set_is_temporarily_hidden_in_editor(True);a.set_actor_enable_collision(False);changed.append(a.get_name())
assert len(changed)==2
assert level.save_current_level()
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear/refinement.json').write_text(json.dumps(dict(opened=changed)),encoding='utf8')
u.SystemLibrary.quit_editor()
