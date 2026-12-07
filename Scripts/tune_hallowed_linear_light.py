"""Adjust only the three authored arena fill lights after rendered review."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
lights=[a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Linear_ArenaFill_')]
assert len(lights)==3
for a in lights:a.light_component.set_editor_property('intensity',100.)
assert level.save_current_level()
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear/light-tuning.json').write_text(json.dumps(dict(fill_lights=3,intensity_cd=100)),encoding='utf8')
u.SystemLibrary.quit_editor()
