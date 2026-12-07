"""Copy current trade/slot presentation through Editor APIs; restore exact original equipment class."""
import unreal as u,json,hashlib,shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeShared';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_content_dir())
sources=['UI/Shop/WBP_Shop.uasset','UI/CharacterMenu/InventoryMenu/WBP_InventorySlot.uasset','UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset']
before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
backup=out/'WBP_WeaponUpgrade_before_shared_style.uasset'
if not backup.exists():shutil.copy2(root/'UI/Forge/WBP_WeaponUpgrade.uasset',backup)
assert u.UmbraSkillEditorLibrary.match_forge_shared_styles()
assert before=={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
def widgets(path):return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(u.load_asset(path))}
w=widgets('/Game/UI/Forge/WBP_WeaponUpgrade');shop=widgets('/Game/UI/Shop/WBP_Shop');slot=widgets('/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot')
for name in ['ForgeWorkbenchFrame','ForgeInventoryFrame']:
    assert w[name].get_editor_property('brush').export_text()==shop['PlayerHeader'].get_editor_property('brush').export_text()
for prefix in ['Masterwork','Temper']:
    for suffix in ['ItemFrame']+['CostFrame'+str(i) for i in range(4)]:
        assert w[prefix+suffix].get_editor_property('brush').export_text()==slot['RarityFrame'].get_editor_property('brush').export_text()
        assert w[prefix+suffix+'InventoryBackground'].get_editor_property('brush').export_text()==slot['SlotBackground'].get_editor_property('brush').export_text()
assert w['ForgeEquipment'].get_class()==u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment').generated_class()
bag=widgets('/Game/UI/Forge/WBP_ForgeInventory');assert 'InventoryFooterFrame' in bag
(out/'migration.json').write_text(json.dumps({'result':'passed','source_hashes':before,'equipment_class':w['ForgeEquipment'].get_class().get_path_name(),'trade_header_brush':shop['PlayerHeader'].get_editor_property('brush').export_text()},ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':u.SystemLibrary.quit_editor()
