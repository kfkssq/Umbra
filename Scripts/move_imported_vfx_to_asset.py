"""One-time editor migration into Content/Asset; never moves binaries via the filesystem."""
import datetime
import json
import pathlib
import shutil
import unreal as u

NAMES = ['ProjectileHitVFX', 'NiagaeaBigVFXPack', 'FANVFXCollection2', 'TeleportationFX']
root = pathlib.Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/VFXOrganization'
backup = out / ('BeforeMove-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)
packages = set()
for name in NAMES:
    assert not list((root / 'Content/Asset' / name).rglob('*.uasset')) and not list((root / 'Content/Asset' / name).rglob('*.umap')), 'Destination already contains assets: ' + name
    packages.update(str(a.package_name) for a in registry.get_assets_by_path('/Game/' + name, recursive=True))
assert packages, 'Nothing to move'
referencers = set(str(p) for package in packages for p in (registry.get_referencers(package, options) or [])) - packages
for name in NAMES:
    shutil.copytree(root / 'Content' / name, backup / name)
for package in referencers:
    if package.startswith('/Game/'):
        for extension in ['.uasset', '.umap']:
            relative = pathlib.Path(package.removeprefix('/Game/') + extension)
            source = root / 'Content' / relative
            if source.exists():
                destination = backup / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
out.mkdir(parents=True, exist_ok=True)
report = {'backup': str(backup), 'source_packages': sorted(packages), 'external_referencers': sorted(referencers), 'moved': []}
for name in NAMES:
    assert u.UmbraAssetOrganizationLibrary.move_imported_vfx_directory(name), name
    report['moved'].append(name)
    (out / 'move.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
u.log('VFX_DIRECTORIES_MOVED')
u.SystemLibrary.quit_editor()
