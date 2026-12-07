"""Create missing editable service screens through UE; never overwrite existing screens."""
import unreal as u
import json
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'ServiceUI'
out.mkdir(parents=True, exist_ok=True)
assert u.UmbraSkillEditorLibrary.create_service_screens(), 'Creation/integration failed; inspect log, do not overwrite manually edited pages'
report = {}
for path in ['/Game/UI/Shop/WBP_Shop', '/Game/UI/Forge/WBP_WeaponUpgrade', '/Game/UI/Skills/WBP_SkillTree']:
    bp = u.load_asset(path)
    assert bp and bp.generated_class()
    widgets = list(u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp))
    report[path] = {'widgets': len(widgets), 'tree': u.UmbraSkillEditorLibrary.describe_widget(bp)}
    assert any(w.get_name() == 'DesignSize' for w in widgets)
(out / 'assets.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.SystemLibrary.quit_editor()
