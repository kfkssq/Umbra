import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ForgeReuse';out.mkdir(exist_ok=True)
report={}
for name,path in {'equipment':'/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment','inventory':'/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory','character':'/Game/UI/CharacterMenu/WBP_CharacterMenu'}.items():
    bp=u.load_asset(path)
    rows=[]
    for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
        r=dict(name=w.get_name(),type=w.get_class().get_path_name(),parent=w.get_parent().get_name() if w.get_parent() else '')
        if isinstance(w.slot,u.CanvasPanelSlot):r.update(position=str(w.slot.get_position()),size=str(w.slot.get_size()),anchors=str(w.slot.get_anchors()))
        if isinstance(w,u.SizeBox):r.update(width=w.get_editor_property('width_override'),height=w.get_editor_property('height_override'))
        rows.append(r)
    report[name]={'tree':rows,'behavior':u.UmbraSkillEditorLibrary.describe_template_behavior(bp)}
(out/'sources.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
