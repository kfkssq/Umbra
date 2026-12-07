"""Read-only editor audit of presentation sources."""
import unreal as u
from pathlib import Path
import json
out = Path(u.Paths.project_saved_dir()) / 'ServiceUI'
out.mkdir(parents=True, exist_ok=True)
paths = ['/Game/UI/CharacterMenu/WBP_CharacterMenu', '/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot', '/Game/UI/Tooltip/WBP_ItemTooltip', '/Game/Asset/fantasy_gui_4/widgets/templates/buttons/W_ButtonBrownSquare_Icon']
report = {}
for path in paths:
    bp = u.load_asset(path)
    report[path] = u.UmbraSkillEditorLibrary.describe_widget(bp)
    report[path + '_style'] = []
    for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
        data = {'name':w.get_name(), 'class':w.get_class().get_name()}
        for prop in ['brush','font','color_and_opacity','background','widget_style','style']:
            try: data[prop] = w.get_editor_property(prop).export_text()
            except Exception: pass
        if len(data)>2: report[path + '_style'].append(data)
(out/'sources.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
