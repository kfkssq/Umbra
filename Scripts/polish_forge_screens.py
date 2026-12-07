"""Apply approved forge presentation revision once using Unreal asset APIs."""
import unreal as u,json,shutil,hashlib
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgePolish';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_content_dir())
sources=['UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset','UI/CharacterMenu/AttributeMenu/WBP_CombatInfo.uasset']
before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
backup=out/'WBP_WeaponUpgrade_before_polish.uasset'
if not backup.exists():shutil.copy2(root/'UI/Forge/WBP_WeaponUpgrade.uasset',backup)
equipment=u.load_asset('/Game/UI/Forge/WBP_ForgeEquipment')
if not equipment:
    equipment=u.AssetToolsHelpers.get_asset_tools().duplicate_asset('WBP_ForgeEquipment','/Game/UI/Forge',u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment'))
    w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(equipment)}
    w['SizeBox_23'].set_height_override(578*1300/426)
    # Keep the portrait at its original size while extending the frame and slot distribution.
    w['SizeBox_60'].set_height_override(1500)
    w['SizeBox_60'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
    w['Image_40'].set_visibility(u.SlateVisibility.COLLAPSED)
    for parent in ['VerticalBox_71','VerticalBox']:
        for child in w[parent].get_all_children():
            child.slot.set_size(u.SlateChildSize(1.0,u.SlateSizeRule.FILL))
            child.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
    u.BlueprintEditorLibrary.compile_blueprint(equipment);assert u.EditorAssetLibrary.save_loaded_asset(equipment,False)
assert u.UmbraSkillEditorLibrary.polish_forge_screens()
assert before=={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert w['ForgePageSwitcher'].get_num_widgets()==2
for name in ['WeaponHint','NextRankTitle','SuccessChance','UpgradeExplanation','ForgeGoldBalance','RankBand','SuccessBand','UpgradeEffectBand']:
    assert name not in w,name
assert str(w['UpgradeButtonLabel'].get_text())=='强化'
slot_size=w['UpgradeWeaponSlot'].slot.get_size();assert slot_size.x==160 and slot_size.y==160
(out/'migration.json').write_text(json.dumps({'result':'passed','source_hashes':before,'tree':u.UmbraSkillEditorLibrary.describe_widget(bp)},ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':u.SystemLibrary.quit_editor()
