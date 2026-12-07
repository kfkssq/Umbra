"""Relocate the user-imported Fab pack through UE, preserving internal layout."""
import json
from pathlib import Path
import unreal as u

source = '/Game/Fire_EXP_Vol01_Free'
target = '/Game/Asset/Fire_EXP_Vol01_Free'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
e = u.EditorAssetLibrary
old = [a for a in r.get_assets_by_path(source, recursive=True)
       if str(a.asset_class_path.asset_name) != 'ObjectRedirector']
if old:
    assert not r.get_assets_by_path(target, recursive=True), 'Destination already populated'
    # Load before moving so broken source packages stop the operation early.
    assert all(a.get_asset() for a in old), 'Source asset failed to load'
    assert e.rename_directory(source, target), 'UE relocation failed'
    assert e.save_directory(target, False, True), 'Save failed'
assets = r.get_assets_by_path(target, recursive=True)
rows = []
for a in assets:
    obj = a.get_asset()
    assert obj, str(a.package_name)
    rows.append(dict(path=str(a.package_name), type=str(a.asset_class_path.asset_name)))
out = Path(u.Paths.project_saved_dir()) / 'FreeFireImport'
out.mkdir(exist_ok=True)
(out / 'assets.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
assert len(rows) == 50, len(rows)
assert sum(x['type'] == 'NiagaraSystem' for x in rows) == 10
dependencies = sorted({str(d) for a in assets for d in r.get_dependencies(
    a.package_name, u.AssetRegistryDependencyOptions(True, True, False, False, False))})
stale = [d for d in dependencies if d.startswith(source + '/')]
redirectors = [str(a.package_name) for a in r.get_assets_by_path(source, recursive=True)
               if str(a.asset_class_path.asset_name) == 'ObjectRedirector']
(out / 'references.json').write_text(json.dumps(dict(dependencies=dependencies,
    stale=stale, redirectors=redirectors), indent=2), encoding='utf-8')
assert not stale, 'Old-root dependencies: ' + str(stale)
u.log('FREE_FIRE_IMPORT_OK: 50 assets loaded, 10 Niagara systems; visual validation pending')
