"""One-time forge composition migration; source character/inventory assets are unchanged."""
import unreal as u,json,shutil,hashlib
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeReuse';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_content_dir())
sources=['UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset','UI/CharacterMenu/InventoryMenu/WBP_Inventory.uasset','UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute.uasset']
before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
if not any(w.get_name()=='ForgeEquipment' for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)):
    backup=out/'WBP_WeaponUpgrade_before_reuse.uasset'
    if not backup.exists():shutil.copy2(root/'UI/Forge/WBP_WeaponUpgrade.uasset',backup)
cell=u.load_asset('/Game/UI/Forge/WBP_ForgeInventorySlot')
if not cell:
    cell=u.AssetToolsHelpers.get_asset_tools().duplicate_asset('WBP_ForgeInventorySlot','/Game/UI/Forge',u.load_asset('/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot'))
    widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(cell)}
    widgets['SizeBox_Root'].set_width_override(58);widgets['SizeBox_Root'].set_height_override(58)
    font=widgets['StackCountText'].get_editor_property('font');font.set_editor_property('size',14);widgets['StackCountText'].set_font(font)
    u.BlueprintEditorLibrary.compile_blueprint(cell);assert u.EditorAssetLibrary.save_loaded_asset(cell,False)
assert u.UmbraSkillEditorLibrary.configure_forge_reuse()
assert u.UmbraSkillEditorLibrary.refine_forge_primary_attributes()
after={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
assert before==after
report={'result':'passed','source_hashes':after}
for path in ['/Game/UI/Forge/WBP_WeaponUpgrade','/Game/UI/Forge/WBP_ForgeInventory','/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute']:
    report[path]=u.UmbraSkillEditorLibrary.describe_widget(u.load_asset(path))
(out/'migration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':u.SystemLibrary.quit_editor()
