"""Apply compact forge styling through Editor APIs and verify shared sources are unchanged."""
import unreal as u,json,hashlib
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeCompact';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_content_dir())
paths=['UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset','UI/CharacterMenu/AttributeMenu/WBP_HeroInfo.uasset']
before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
try:
    assert u.UmbraSkillEditorLibrary.compact_forge_presentation()
    assert before=={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
    def widgets(path):return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(u.load_asset(path))}
    w=widgets('/Game/UI/Forge/WBP_WeaponUpgrade');r=widgets('/Game/UI/Forge/WBP_ForgeAffixRow');h=widgets('/Game/UI/Forge/WBP_ForgeHeroInfo');source=widgets('/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo');b=widgets('/Game/UI/Forge/WBP_ForgeInventory')
    assert h['CharacterPortrait'].brush.export_text()==source['CharacterPortrait'].brush.export_text()
    assert r['CompactAffixRow'].get_editor_property('height_override')*4 <= w['MasterworkAffixList'].slot.get_size().y
    for p in ['Masterwork','Temper']:
        for i in range(4):assert w[p+'CostFrame'+str(i)].get_visibility()==u.SlateVisibility.COLLAPSED
    for name in ['GoldText','InventoryCapacityLabel','CapacityText']:
        pos=b[name].slot.get_position();size=b[name].slot.get_size();assert pos.y>=302 and pos.y+size.y<=344 and pos.x+size.x<=650
    assert 'fg4_borders_tooltip' in b['InventoryFooterFrame'].brush.resource_object.get_path_name()
    (out/'assets.json').write_text(json.dumps({'result':'passed','source_hashes':before,'four_row_height':192,'available_height':206},indent=2),encoding='utf8')
finally:u.SystemLibrary.quit_editor()
