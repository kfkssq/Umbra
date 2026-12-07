"""Editor-only adjustment of slot 4 VFX size; other gameplay tuning is preserved."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/GuardShield';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_Guard');assert d
backup=out/('DA_Guard-before-size-'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset')
shutil.copy2(root/'Content/Skills/Greystone/DA_Guard.uasset',backup)
d.set_editor_properties(dict(active_effect_offset=u.Vector(0,0,-114),active_effect_scale=u.Vector(2.5,2.5,2.5)))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'size-configuration.json').write_text(json.dumps(dict(scale=[2.5,2.5,2.5],offset=[0,0,-114],backup=str(backup)),indent=2),encoding='utf-8')
u.log('GUARD_FULL_BODY_SIZE_SAVED')
