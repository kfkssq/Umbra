"""Migrate staged assets using UE AssetTools; never overwrite existing destination packs."""
import unreal as u
import json
from pathlib import Path

stage = Path(u.Paths.project_dir()).resolve()
assert stage.name == 'Stage' and stage.parent.name == 'ImportDarkKnightBlink'
target = stage.parents[2] / 'Content'
assert (target.parent / 'Umbra.uproject').exists()
for name in ['DarkKnight01', 'BlinkAndDashVFX']:
    assert not (target / 'Asset' / name).exists(), 'Destination already exists'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
packages = [str(a.package_name) for a in r.get_assets_by_path('/Game/Asset', recursive=True)
            if str(a.asset_class_path.asset_name) != 'ObjectRedirector']
assert packages
options = u.MigrationOptions()
options.set_editor_property('prompt', False)
options.set_editor_property('asset_conflict', u.AssetMigrationConflict.SKIP)
u.AssetToolsHelpers.get_asset_tools().migrate_packages(packages, str(target), options)
(stage.parent / 'migration.json').write_text(json.dumps({'target':str(target),'packages':packages},indent=2),encoding='utf8')
u.log('DARK_KNIGHT_BLINK_MIGRATED')
