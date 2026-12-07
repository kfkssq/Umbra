"""Save the orbit duration through the matching Unreal Editor; preserve all other tuning."""
import unreal as u
from pathlib import Path
import datetime,shutil
root=Path(u.Paths.project_dir()).resolve()
p=root/'Content/Skills/Greystone/DA_SwordStorm.uasset'
b=root/'Saved/SwordStorm/Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')/p.name
b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,b)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_duration',10.)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
u.log('ORBIT_DURATION_SAVED 10 seconds')
