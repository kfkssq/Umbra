"""Restore only the HUD experience strip through the matching Unreal Editor."""
import unreal as u
from pathlib import Path
import hashlib,json
root=Path(u.Paths.project_content_dir()).resolve()/'UI'
out=Path(u.Paths.project_saved_dir()).resolve()/'ExperienceBarRestore';out.mkdir(exist_ok=True)
def hashes():return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*.uasset')}
before=hashes()
assert u.UmbraSkillEditorLibrary.restore_hero_experience_bar_style()
bp=u.load_asset('/Game/UI/HUD/WBP_PlayerExperienceBar')
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
bar=widgets['W_ProgressBar_Red']
mat=bar.get_editor_property('ProgressBarMaterial')
assert mat.get_name()=='MI_ExperienceBar_Preview'
assert mat.get_editor_property('parent').get_name()=='Mat_GUI_ProgressBar_Violet'
after=hashes();changed=[p for p in after if before.get(p)!=after[p]]
assert set(changed)<={'HUD/WBP_PlayerExperienceBar.uasset'},changed
(out/'configure.json').write_text(json.dumps(dict(result='passed',changed=changed,material=mat.get_path_name()),indent=2),encoding='utf8')
u.log('EXPERIENCE_BAR_RESTORED_ONLY')
