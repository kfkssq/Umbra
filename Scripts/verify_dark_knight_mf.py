"""Read-only imported asset dependency and actual mesh skeleton audit."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Umbra'
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
report = {'assets': [], 'missing': [], 'old_paths': [], 'redirectors': [], 'meshes': []}
options = u.AssetRegistryDependencyOptions(include_soft_package_references=True,
    include_hard_package_references=True, include_searchable_names=False,
    include_soft_management_references=False, include_hard_management_references=False)
for a in r.get_assets_by_path('/Game/Asset/DarkKnightMaleFemale', recursive=True):
    path = str(a.package_name)
    obj = a.get_asset()
    assert obj, path
    kind = str(a.asset_class_path.asset_name)
    report['assets'].append({'path': path, 'class': kind})
    if kind == 'ObjectRedirector':
        report['redirectors'].append(path)
    if isinstance(obj, u.SkeletalMesh):
        c = u.SkeletalMeshComponent()
        c.set_skeletal_mesh_asset(obj)
        bones = [str(c.get_bone_name(i)) for i in range(c.get_num_bones())]
        report['meshes'].append({'path': path, 'skeleton': obj.skeleton.get_path_name(), 'bones': bones})
    for dep in r.get_dependencies(a.package_name, options):
        dep = str(dep)
        if dep.startswith('/Game/Dark_Knight/'):
            report['old_paths'].append([path, dep])
        if dep.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(dep):
            report['missing'].append([path, dep])
(project / 'Saved/ImportDarkKnightMF/verification.json').write_text(json.dumps(report, indent=2), encoding='utf8')
assert len(report['assets']) == 232, len(report['assets'])
assert not report['missing'] and not report['old_paths'] and not report['redirectors']
u.log('DARK_KNIGHT_MF_VERIFY_COMPLETE')
