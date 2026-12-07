"""UE editor migration: center the load bar and use equal 16-unit side gaps."""
import unreal as u
import json
from pathlib import Path
# The legacy starter predates weighted production templates. Preserve authored
# positive overrides, but migrate its missing weight using the same sword tuning.
config=json.loads((Path(u.Paths.project_dir())/'Scripts/EquipmentImport/random_equipment_v2.json').read_text(encoding='utf8'))
sword=u.load_asset('/Game/Items/Weapons/DA_Item_TestSword')
assert sword
if sword.weight==0:
    sword.set_editor_property('weight',float(config['weapon_types']['OneHandedSword']['load']))
    assert u.EditorAssetLibrary.save_loaded_asset(sword,False)
assert sword.weight>0
assert u.UmbraSkillEditorLibrary.add_equipment_load_ui()
u.log('EQUIPMENT_LOAD_LAYOUT_SAVED')
