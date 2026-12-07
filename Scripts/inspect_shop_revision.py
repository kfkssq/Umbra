import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopRevision'
out.mkdir(exist_ok=True)
report={}
for path in ['/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory','/Game/UI/CharacterMenu/WBP_CharacterMenu']:
    bp=u.load_asset(path)
    report[path]=u.UmbraSkillEditorLibrary.describe_widget(bp)
    report[path+'_widgets']=[]
    for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
        entry={'name':w.get_name(),'class':w.get_class().get_name()}
        for key in ['widget_style','brush']:
            try:entry[key]=w.get_editor_property(key).export_text()
            except Exception:pass
        report[path+'_widgets'].append(entry)
for name in ['Icons_UI/Icon_trade','BonusIcons/TransparentVersion/Trade_eq_icon_nb']:
    obj=u.load_asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/'+name)
    task=u.AssetExportTask();task.object=obj;task.filename=str(out/(obj.get_name()+'.png'));task.automated=True;task.prompt=False;task.exporter=u.TextureExporterPNG()
    assert u.Exporter.run_asset_export_task(task)
(out/'sources.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
