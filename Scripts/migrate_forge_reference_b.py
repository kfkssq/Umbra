"""Apply the approved reference-B layout once; backup existing bytes without altering them."""
import unreal as u
from pathlib import Path
import json, shutil
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeReference'
out.mkdir(parents=True,exist_ok=True)
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
assert bp
before={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
if 'ReferenceBLayout' not in before:
    backup=out/'WBP_WeaponUpgrade_before_reference_b.uasset'
    assert not backup.exists(), 'Keep previous backup; inspect before attempting another migration'
    shutil.copy2(Path(u.Paths.project_content_dir())/'UI/Forge/WBP_WeaponUpgrade.uasset',backup)
    (out/'before.txt').write_text(u.UmbraSkillEditorLibrary.describe_widget(bp),encoding='utf8')
assert u.UmbraSkillEditorLibrary.migrate_forge_reference_b()
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
expected={'ForgeWorkbench':(8,62,684,966),'ForgeInventory':(1226,62,686,966),'ForgeWeaponGrid':(40,662,606,242)}
reused='ForgeBackpack' in widgets
if reused:
    expected.pop('ForgeWeaponGrid')
    expected['ForgeBackpack']=(18,606,650,344)
report={}
for name,rect in expected.items():
    slot=widgets[name].slot
    pos,size=slot.get_position(),slot.get_size()
    actual=[pos.x,pos.y,size.x,size.y]
    assert all(abs(a-b)<.01 for a,b in zip(actual,rect)),(name,actual)
    report[name]=actual
assert widgets['DesignSize'].get_editor_property('width_override')==1920
assert widgets['DesignSize'].get_editor_property('height_override')==1080
if not reused:
    assert len([w for n,w in widgets.items() if n.startswith('ForgeWeaponGrid_') and isinstance(w,u.CanvasPanel)])==33
assert not widgets['UpgradeButton'].get_is_enabled()
assert 'OpaqueBacking' not in widgets
report.update(reference='Diablo-4-Season-4-3.jpg',reference_size=[1920,1080],inventory_columns=11,inventory_rows=3,result='passed')
if reused:report.update(inventory_columns=10,inventory_rows='runtime capacity / scroll',reused_character_and_inventory=True)
(out/'layout.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__ == '__main__':
    u.SystemLibrary.quit_editor()
