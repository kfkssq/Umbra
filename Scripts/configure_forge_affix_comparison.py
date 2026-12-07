"""Author editable comparison widgets; preserve the shared character and inventory sources."""
import unreal as u, json, hashlib, shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeAffixes';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_content_dir())
sources=['UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset','UI/CharacterMenu/InventoryMenu/WBP_InventorySlot.uasset','UI/Shop/WBP_Shop.uasset']
before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
backup=out/'WBP_WeaponUpgrade_before_affixes.uasset'
if not backup.exists():shutil.copy2(root/'UI/Forge/WBP_WeaponUpgrade.uasset',backup)
assert u.UmbraSkillEditorLibrary.configure_forge_affix_comparison()
assert before=={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for p in ['Masterwork','Temper']:
    assert w[p+'ItemFrame'].get_visibility()==u.SlateVisibility.COLLAPSED
    assert isinstance(w[p+'AffixList'],u.ScrollBox)
assert w['ForgeEquipment'].get_class()==u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment').generated_class()
(out/'migration.json').write_text(json.dumps({'result':'passed','source_hashes':before},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
