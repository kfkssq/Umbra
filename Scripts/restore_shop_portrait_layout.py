"""Restore the pre-party shop layout through UE; keep the approved HUD unchanged."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PartyTemplateReview'
bp=u.load_asset('/Game/UI/Shop/WBP_Shop')
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for name in ['PartyCharacter0','PartyCharacter1']:
    if name in widgets: widgets[name].remove_from_parent()
for name in ['PlayerPortrait','PartyPortraitFrame0Scale']:
    widgets[name].set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
for name in ['PartyPortraitFrame1Scale','PartyPortraitFrame2Scale']:
    widgets[name].set_visibility(u.SlateVisibility.COLLAPSED)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
actual=[w.get_name() for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)]
before=json.loads((out/'before-install.json').read_text(encoding='utf8'))['/Game/UI/Shop/WBP_Shop']
assert set(actual)==set(before),'original shop widget tree restored'
(out/'shop-restored.json').write_text(json.dumps({'result':'passed','original_widget_names_restored':True,'count':len(actual)},indent=2),encoding='utf8')
u.log('SHOP_PRE_PARTY_LAYOUT_RESTORED')
