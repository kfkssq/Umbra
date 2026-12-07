"""Configure focus mobile casting without changing timing, buff values or cosmetics."""
import unreal as u,json,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/BattleFocusMobile';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus');assert d
p='/Game/Skills/Greystone/A_BattleFocus_Mobile'
a=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.EditorAssetLibrary.duplicate_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Cast',p)
assert a;a.set_editor_properties(dict(force_root_lock=True,enable_root_motion=False));save(a)
m=d.montage;assert m
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(m,a,1);save(m)
(out/'configuration.json').write_text(json.dumps(dict(animation=a.get_path_name(),montage=m.get_path_name(),root_motion=a.get_editor_property('enable_root_motion'),root_lock=a.get_editor_property('force_root_lock'),play_rate=d.play_rate,strike_time=d.strike_time,focus_duration=d.focus_duration),indent=2),encoding='utf-8')
u.log('BATTLE_FOCUS_MOBILE_CONFIGURED')
