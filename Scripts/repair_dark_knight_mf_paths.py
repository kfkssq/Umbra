"""Repair source-pack stale texture soft paths using unique packaged textures."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Umbra'
out = project / 'Saved/ImportDarkKnightMF'
report = json.loads((out / 'verification.json').read_text())
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
textures = [a for a in r.get_assets_by_path('/Game/Asset/DarkKnightMaleFemale', recursive=True)
            if str(a.asset_class_path.asset_name) == 'Texture2D']
changes = []
def soft(path):
    return u.SoftObjectPath(path + '.' + path.rsplit('/', 1)[1])
for package, missing in report['missing']:
    assert package.startswith('/Game/Asset/DarkKnightMaleFemale/')
    assert missing.startswith('/Game/Dark_Knight/Textures/')
    matches = [a for a in textures if str(a.asset_name) == missing.rsplit('/', 1)[1]]
    assert len(matches) == 1, [missing, len(matches)]
    target = str(matches[0].package_name)
    asset = u.load_asset(package)
    u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths(
        [asset.get_outermost()], {soft(missing): soft(target)})
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
    changes.append([package, missing, target])
(out / 'path-repairs.json').write_text(json.dumps(changes, indent=2), encoding='utf8')
u.log('DARK_KNIGHT_MF_REPAIR_COMPLETE')
