"""Check compact Designer contract, render sizes, then exercise actual Gideon interactions."""
import unreal as u
import runpy,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DialogueCompact'
out.mkdir(parents=True,exist_ok=True)
bp=u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert widgets['DialoguePanel'].slot.get_size()==u.Vector2D(1080,270)
for name in ['MerchantPortrait','PlayerPortrait']:
    resource=widgets[name].brush.resource_object
    assert isinstance(resource,u.Texture2D), name
    shop=u.load_asset('/Game/UI/Shop/WBP_Shop')
    shop_widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(shop)}
    assert resource==shop_widgets[name].brush.resource_object,name
    assert widgets[name].brush.export_text()==shop_widgets[name].brush.export_text(),name
assert widgets['DialoguePanelFrame'].brush.export_text()==shop_widgets['PlayerHeader'].brush.export_text()
assert widgets['DialoguePanelFrame'].color_and_opacity==u.LinearColor(1,1,1,1)
assert widgets['DialoguePanelFill'].get_visibility()==u.SlateVisibility.COLLAPSED
for name in ['TradeResponseButton','RumourResponseButton','UpgradeResponseButton','LeaveResponseButton']:
    assert widgets[name].get_editor_property('widget_style').normal.tint_color.specified_color.a==0
for width,height in [(1440,900),(1280,720)]:
    assert u.UmbraSkillEditorLibrary.render_service_screen(bp,str(out/('dialogue_'+str(width)+'.png')),u.Vector2D(width,height))
(out/'layout.json').write_text(json.dumps({'size':[1080,270],'reference_canvas':[1440,900],'portraits':[widgets[n].brush.resource_object.get_path_name() for n in ['MerchantPortrait','PlayerPortrait']]},indent=2),encoding='utf8')
runpy.run_path(u.Paths.project_dir()+'Scripts/smoke_gideon_services.py')
