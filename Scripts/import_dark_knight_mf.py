"""UE-only staged relocation/migration. Select phase with a Saved JSON file."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Stage' and project.parent.name == 'ImportDarkKnightMF'
phase = json.loads((project.parent / 'phase.json').read_text())['phase']
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
root = '/Game/Asset/DarkKnightMaleFemale/Dark_Knight'
if phase == 'stage':
    assert not r.get_assets_by_path(root, recursive=True)
    assert u.EditorAssetLibrary.rename_directory('/Game/Dark_Knight', root)
    assert u.EditorAssetLibrary.save_directory(root, False, True)
elif phase == 'migrate':
    target = project.parents[2] / 'Content'
    assert (target.parent / 'Umbra.uproject').exists()
    assert not (target / 'Asset/DarkKnightMaleFemale').exists()
    packages = [str(a.package_name) for a in r.get_assets_by_path(root, recursive=True)
                if str(a.asset_class_path.asset_name) != 'ObjectRedirector']
    assert len(packages) == 232, len(packages)
    options = u.MigrationOptions()
    options.set_editor_property('prompt', False)
    options.set_editor_property('asset_conflict', u.AssetMigrationConflict.SKIP)
    u.AssetToolsHelpers.get_asset_tools().migrate_packages(packages, str(target), options)
    (project.parent / 'migration.json').write_text(json.dumps(packages, indent=2), encoding='utf8')
else:
    raise ValueError(phase)
u.log('DARK_KNIGHT_MF_' + phase.upper() + '_COMPLETE')
