"""Targeted UE authoring; no shared character, inventory or forge frame changes."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ForgeUpgrade';out.mkdir(exist_ok=True)
assert u.UmbraForgeUpgradeEditorLibrary.configure()
saved=['/Game/UI/Forge/WBP_WeaponUpgrade']
for row in [*range(10100,10108),10140]:
 path=f'/Game/Items/NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_{row}'
 item=u.load_asset(path)
 description='精铸材料。用于装备强化至 +25。' if row==10140 else f'精铸材料。用于装备强化至 +{(row-10100)*3+1}～+{(row-10100)*3+3}。'
 item.set_editor_property('flavor_text',description)
 assert u.EditorAssetLibrary.save_loaded_asset(item,False)
 saved.append(path)
(out/'assets.json').write_text(json.dumps({'saved':saved},ensure_ascii=False,indent=2),encoding='utf8')
