"""Configure skill 1 quick cast/range through UE; preserve its presentation and speed."""
import unreal as u
from pathlib import Path
import json
wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
wave.set_editor_properties(dict(quick_cast=True,target_line_length=1500.,projectile_lifetime=1500./wave.projectile_initial_speed))
assert u.EditorAssetLibrary.save_loaded_asset(wave,False)
out=Path(u.Paths.project_saved_dir())/'SlashWaveVFX'
(out/'quickcast-config.json').write_text(json.dumps(dict(quick_cast=wave.quick_cast,range=wave.target_line_length,speed=wave.projectile_initial_speed,lifetime=wave.projectile_lifetime),indent=2))
