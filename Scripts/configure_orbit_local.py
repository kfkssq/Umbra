"""Save the project ribbon's owner-centered simulation bindings; preserve DA/art tuning."""
import datetime
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
d = u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
trail = d.orbit_trail_niagara
assert trail and trail.get_path_name().startswith('/Game/Skills/')
source = root / 'Content' / (trail.get_path_name().split('.')[0].removeprefix('/Game/') + '.uasset')
backup = root / 'Saved/OrbitLocal/Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, backup / source.name)
assert u.UmbraSkillEditorLibrary.bind_orbit_tuning(trail, True, d.orbit_trail_material)
assert u.EditorAssetLibrary.save_loaded_asset(trail, False)
u.log('ORBIT_LOCAL_CONFIGURED: DA values, aura and materials were preserved')
