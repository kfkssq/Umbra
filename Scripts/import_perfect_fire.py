"""Stage vendor assets under original root, relocate in UE, then migrate."""
import unreal as u
import json
from pathlib import Path
p = Path(u.Paths.project_dir()).resolve()
assert p.name == 'PerfectFireStage'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
target = '/Game/Asset/Vefects/Free_Fire'
assert u.EditorAssetLibrary.rename_directory('/Game/Vefects/Free_Fire', target)
assert u.EditorAssetLibrary.save_directory(target, False, True)
assets = r.get_assets_by_path(target, recursive=True)
packages = [str(a.package_name) for a in assets if str(a.asset_class_path.asset_name) != 'ObjectRedirector']
assert packages and all(a.get_asset() for a in assets)
options = u.MigrationOptions()
options.set_editor_property('prompt', False)
options.set_editor_property('asset_conflict', u.AssetMigrationConflict.SKIP)
u.AssetToolsHelpers.get_asset_tools().migrate_packages(packages, str(p.parents[1] / 'Content'), options)
(p / 'import.json').write_text(json.dumps(packages, indent=2), encoding='utf-8')
u.log('PERFECT_FIRE_MIGRATED ' + str(len(packages)))
