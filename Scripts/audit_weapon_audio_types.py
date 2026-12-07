"""Read actual equip-enabled weapon definitions; filenames are not type evidence."""
import json
from pathlib import Path
import unreal as u

registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
rows = []
for asset in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra', 'UmbraItemDefinition'), True):
    item = asset.get_asset()
    if item and item.get_editor_property('weapon'):
        rows.append(dict(path=item.get_path_name(), name=str(item.get_editor_property('display_name')),
                         weapon=str(item.weapon_type), enabled=item.get_editor_property('equipping_enabled')))
out = Path(u.Paths.project_saved_dir()).resolve() / 'AttackSwing'
out.mkdir(parents=True, exist_ok=True)
(out / 'weapon-types.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf8')
