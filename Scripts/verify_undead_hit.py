"""Read-only load and dependency audit of both imported packs in Umbra."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Umbra'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
report = {'assets': [], 'redirectors': [], 'missing': [], 'old_paths': []}
options = u.AssetRegistryDependencyOptions(include_soft_package_references=True,
    include_hard_package_references=True, include_searchable_names=False,
    include_soft_management_references=False, include_hard_management_references=False)
for root in ['/Game/Asset/Undead_Knight', '/Game/Asset/UltimateHitReactionSystem']:
    for a in r.get_assets_by_path(root, recursive=True):
        path = str(a.package_name)
        obj = a.get_asset()
        assert obj, path
        kind = str(a.asset_class_path.asset_name)
        if kind == 'ObjectRedirector':
            report['redirectors'].append(path)
        report['assets'].append({'path': path, 'class': kind})
        for dep in r.get_dependencies(a.package_name, options):
            dep = str(dep)
            if dep.startswith(('/Game/Undead_Knight/', '/Game/UltimateHitReactionSystem/')):
                report['old_paths'].append([path, dep])
            if dep.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(dep):
                report['missing'].append([path, dep])
out = project / 'Saved/ImportUndeadHit/verification.json'
out.write_text(json.dumps(report, indent=2), encoding='utf8')
assert len(report['assets']) == 631, len(report['assets'])
assert not report['redirectors'] and not report['missing'] and not report['old_paths'], str(out)
u.log('UNDEAD_HIT_VERIFY_COMPLETE')
