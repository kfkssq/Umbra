"""Remove the imported DarkKnight01 pack only after checking all external referencers."""
import hashlib
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert (project / 'Umbra.uproject').exists()
roots = ['/Game/Asset/DarkKnight01', '/Game/__ExternalActors__/Asset/DarkKnight01',
         '/Game/__ExternalObjects__/Asset/DarkKnight01']
report_path = project / 'Saved/ImportDarkKnightBlink/removal.json'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
def belongs(path):
    return any(path == root or path.startswith(root + '/') for root in roots)
def vfx_hashes():
    base = project / 'Content/Asset/BlinkAndDashVFX'
    return {str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in base.rglob('*') if p.is_file()}
before = vfx_hashes()
assert before, 'BlinkAndDashVFX must remain present'
assets = [a for root in roots for a in r.get_assets_by_path(root, recursive=True)]
opts = u.AssetRegistryDependencyOptions(include_hard_package_references=True,
    include_soft_package_references=True, include_searchable_names=True,
    include_hard_management_references=True, include_soft_management_references=True)
external = []
for a in assets:
    for ref in r.get_referencers(a.package_name, opts) or []:
        if not belongs(str(ref)):
            external.append([str(a.package_name), str(ref)])
report = {'roots': roots, 'assets_before': len(assets), 'external_referencers': external}
report_path.write_text(json.dumps(report, indent=2), encoding='utf8')
assert not external, 'External references found; no deletion performed'
# Editor deletion manages package references; the map is removed before its support assets.
for a in assets:
    if str(a.asset_class_path.asset_name) == 'World':
        assert u.EditorAssetLibrary.delete_asset(str(a.package_name))
for root in roots:
    if u.EditorAssetLibrary.does_directory_exist(root):
        assert u.EditorAssetLibrary.delete_directory(root), root
remaining = [str(p) for root in roots
             for p in (project/'Content'/root.removeprefix('/Game/')).rglob('*') if p.is_file()]
report.update(remaining_files=remaining, vfx_file_count=len(before), vfx_unchanged=before == vfx_hashes())
report['passed'] = not remaining and report['vfx_unchanged']
report_path.write_text(json.dumps(report, indent=2), encoding='utf8')
assert report['passed'], report
u.log('DARK_KNIGHT_REMOVAL_PASSED')
