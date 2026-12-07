"""Migrate only the isolated, relocated packs into Umbra without overwrites."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Stage' and project.parent.name == 'ImportUndeadHit'
target = project.parents[2] / 'Content'
assert (target.parent / 'Umbra.uproject').exists()
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
packages = []
for name in ['Undead_Knight', 'UltimateHitReactionSystem']:
    assert not (target / 'Asset' / name).exists()
    packages += [str(a.package_name) for a in r.get_assets_by_path('/Game/Asset/' + name, recursive=True)
                 if str(a.asset_class_path.asset_name) != 'ObjectRedirector']
assert len(packages) == 631, len(packages)
options = u.MigrationOptions()
options.set_editor_property('prompt', False)
options.set_editor_property('asset_conflict', u.AssetMigrationConflict.SKIP)
u.AssetToolsHelpers.get_asset_tools().migrate_packages(packages, str(target), options)
(project.parent / 'migration.json').write_text(json.dumps(packages, indent=2), encoding='utf8')
u.log('UNDEAD_HIT_MIGRATION_COMPLETE')
