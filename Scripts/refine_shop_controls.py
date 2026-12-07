"""Explicit user-approved shop revision; preserves original asset layout and inventory binding."""
import unreal as u,json,shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopRevision'
out.mkdir(exist_ok=True)
backup=out/'WBP_Shop_before_controls.uasset'
if not backup.exists():shutil.copy2(Path(u.Paths.project_content_dir())/'UI/Shop/WBP_Shop.uasset',backup)
assert u.UmbraSkillEditorLibrary.refine_shop_controls()
shop=u.load_asset('/Game/UI/Shop/WBP_Shop')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(shop)}
for name in ['PlayerOfferGrid','MerchantOfferGrid']:
    assert w[name].get_parent()==w['ReferenceALayout']
    assert w[name].get_children_count()==24
for side in ['Player','Merchant']:
    for i in range(5):
        button=w[f'{side}BackpackFilter{i}']
        assert button.get_class().get_name()=='W_ButtonBrownSquare_1_C'
        assert button.slot.get_position().x<0 if side=='Player' else button.slot.get_position().x>=1352
assert w['LeaveResponseButton'].slot.get_position().x>1352
assert 'BalanceIcon' in w
for name in ['PlayerName','PlayerOfferValue','MerchantOfferValue','MerchantCaption','BarterModeLabel']:
    assert w[name].get_visibility()==u.SlateVisibility.COLLAPSED
(out/'layout.json').write_text(json.dumps({'result':'passed','tree':u.UmbraSkillEditorLibrary.describe_widget(shop)},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
