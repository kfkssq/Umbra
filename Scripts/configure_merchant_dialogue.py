"""Create the editable merchant dialogue WBP through UE; never overwrite existing assets."""
import unreal as u
import json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve() / 'MerchantDialogue'
out.mkdir(parents=True, exist_ok=True)
assert u.UmbraSkillEditorLibrary.create_merchant_dialogue()
bp = u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
assert bp and bp.generated_class()
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert isinstance(widgets['DialogueBodyScroll'], u.ScrollBox)
for name in ['TradeResponseButton','RumourResponseButton','UpgradeResponseButton','LeaveResponseButton']:
    assert isinstance(widgets[name], u.Button)
assert 'WindowFrame' not in widgets, 'Full-screen background must not obscure the world'
(out / 'assets.json').write_text(json.dumps({'asset':bp.get_path_name(), 'widgets':len(widgets), 'tree':u.UmbraSkillEditorLibrary.describe_widget(bp)},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
