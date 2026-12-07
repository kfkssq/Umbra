"""Save the shared slot-five footprint through Unreal Editor; no PIE."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/RecoveryRadius'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
assert d
before=d.radius
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
d.set_editor_property('radius',300.)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(before=before,after=d.radius),indent=2),encoding='utf-8')
u.log('RECOVERY_RADIUS_SAVED')
