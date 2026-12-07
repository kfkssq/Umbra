"""Shorten only the skill 6 sword ribbon lifetime; retain all other authored tuning."""
import unreal as u,json,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/BattleFocusTrailShort';out.mkdir(exist_ok=True)
p='/Game/Skills/Greystone/DA_BattleFocus';d=u.load_asset(p);assert d
src=root/'Content/Skills/Greystone/DA_BattleFocus.uasset'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True,exist_ok=True);shutil.copy2(src,backup/src.name)
before=d.focus_trail_lifetime
d.set_editor_property('focus_trail_lifetime',.08)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(before=before,after=d.focus_trail_lifetime,asset=p),indent=2),encoding='utf-8')
u.log('FOCUS_TRAIL_SHORTENED')
