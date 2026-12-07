"""Explicit approved shop migration; source assets untouched, original shop backed up once."""
import unreal as u
import json, shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopReferenceA'
out.mkdir(parents=True,exist_ok=True)
shop=u.load_asset('/Game/UI/Shop/WBP_Shop')
assert shop
before={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(shop)}
if 'ReferenceALayout' not in before:
    backup=out/'WBP_Shop_before_reference_a.uasset'
    assert not backup.exists(), 'Existing backup: inspect before repeating a partial migration'
    shutil.copy2(Path(u.Paths.project_content_dir())/'UI/Shop/WBP_Shop.uasset',backup)
    (out/'before.txt').write_text(u.UmbraSkillEditorLibrary.describe_widget(shop),encoding='utf8')
path='/Game/UI/Shop/WBP_TradeItemSlot'
if not u.EditorAssetLibrary.does_asset_exist(path):
    cell=u.AssetToolsHelpers.get_asset_tools().duplicate_asset('WBP_TradeItemSlot','/Game/UI/Shop',u.load_asset('/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot'))
    widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(cell)}
    widgets['SizeBox_Root'].set_width_override(56)
    widgets['SizeBox_Root'].set_height_override(56)
    font=widgets['StackCountText'].get_editor_property('font');font.set_editor_property('size',14)
    widgets['StackCountText'].set_font(font)
    u.BlueprintEditorLibrary.compile_blueprint(cell)
    assert u.EditorAssetLibrary.save_loaded_asset(cell,False)
assert u.UmbraSkillEditorLibrary.migrate_shop_reference_a()
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(shop)}
# Final visual pass: original brown panel, existing project portraits and reference cell pitch.
brown=u.load_asset('/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_simple')
for name in ['OuterBrownFrame','PlayerHeader','MerchantHeader','PlayerInventoryFrame','MerchantInventoryFrame','PlayerOfferFrame','MerchantOfferFrame','BarterCrestFrame']:
    brush=widgets[name].get_editor_property('brush')
    brush.set_editor_property('resource_object',brown)
    widgets[name].set_brush(brush)
for name,asset in [('PlayerPortrait','T_PlayerDialogue'),('MerchantPortrait','T_GideonDialogue')]:
    texture=u.load_asset('/Game/UI/Dialogue/Portraits/'+asset)
    assert texture
    widgets[name].set_brush_from_texture(texture)
font=widgets['DialoguePanelHeading'].get_editor_property('font');font.set_editor_property('size',20)
widgets['DialoguePanelHeading'].set_font(font)
for name in ['PlayerOfferGrid','MerchantOfferGrid']:
    widgets[name].set_slot_padding(u.Margin(0.5,0.5,0.5,0.5))
for name in ['WBP_TradePlayerInventory','WBP_TradeMerchantInventory']:
    bp=u.load_asset('/Game/UI/Shop/'+name)
    parts={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
    parts['InventoryScroll'].slot.set_size(u.Vector2D(350,762))
    parts['InventoryGrid'].set_slot_padding(u.Margin(0.5,0.5,0.5,0.5))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.BlueprintEditorLibrary.compile_blueprint(shop)
assert u.EditorAssetLibrary.save_loaded_asset(shop,False)
assert 'TradeSummary' not in widgets and 'ReferenceALayout' in widgets
for name in ['OuterBrownFrame','PlayerHeader','MerchantHeader','PlayerOfferFrame','MerchantOfferFrame']:
    assert widgets[name].get_editor_property('color_and_opacity')==u.LinearColor(1,1,1,1)
assert widgets['DesignSize'].get_editor_property('width_override')==1920
assert widgets['DesignSize'].get_editor_property('height_override')==1080
assert widgets['PlayerOfferGrid'].get_children_count()==24
assert widgets['MerchantOfferGrid'].get_children_count()==24
for name,live in [('WBP_TradePlayerInventory',True),('WBP_TradeMerchantInventory',False)]:
    cdo=u.get_default_object(u.load_asset('/Game/UI/Shop/'+name).generated_class())
    assert cdo.bind_inventory_data==live and not cdo.allow_item_transfers
    assert cdo.get_editor_property('columns')==6
(out/'layout.json').write_text(json.dumps(dict(result='passed',reference=[1920,1080],window=[284,0,1352,1008],inventory_columns=6,offer_columns_per_side=2,offer_slots_per_side=24,tree=u.UmbraSkillEditorLibrary.describe_widget(shop)),ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
