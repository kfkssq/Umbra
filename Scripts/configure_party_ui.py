"""Install the approved C whole template; no third-party source edits."""
import unreal as u, json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve()/'PartyTemplateReview'
out.mkdir(exist_ok=True)
paths = ['/Game/UI/HUD/WBP_CombatHUD', '/Game/UI/Shop/WBP_Shop']
before = {}
for path in paths:
    bp = u.load_asset(path)
    before[path] = [w.get_name() for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)]
if not (out/'before-install.json').exists():
    (out/'before-install.json').write_text(json.dumps(before,indent=2),encoding='utf8')
assert u.UmbraSkillEditorLibrary.configure_party_ui(), 'whole-template authoring failed'
report = {}
for path in paths:
    bp = u.load_asset(path)
    entries = [w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp) if isinstance(w,u.UmbraPartyEntry)]
    assert len(entries)==2
    assert sorted(w.character_index for w in entries)==[0,1]
    report[path] = [w.get_name() for w in entries]
(out/'installed.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
