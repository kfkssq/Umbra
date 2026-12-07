"""Retune skill 1 and opt it into mobile casting; run inside matching UE Editor."""
import unreal as u,json
from pathlib import Path
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
fields=['play_rate','windup_duration','projectile_initial_speed','projectile_max_speed','target_line_length','cast_while_moving']
before={k:str(w.get_editor_property(k)) for k in fields}
w.set_editor_properties(dict(play_rate=.8,windup_duration=.5,projectile_initial_speed=1800.,projectile_max_speed=1800.,projectile_lifetime=w.target_line_length/1800.,cast_while_moving=True))
assert u.EditorAssetLibrary.save_loaded_asset(w,False)
(Path(u.Paths.project_saved_dir())/'SlashWaveVFX/mobile-config.json').write_text(json.dumps(dict(before=before,after={k:str(w.get_editor_property(k)) for k in fields},release_delay=w.get_release_delay()),indent=2))
