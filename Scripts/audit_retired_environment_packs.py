"""Read-only package reference audit before removing the two rejected environment packs."""
import unreal as u,json
from pathlib import Path
p=Path(u.Paths.project_dir()).resolve()
out=p/'Saved/RetiredEnvironmentPacks';out.mkdir(exist_ok=True)
roots=['/Game/Asset/Lordenfel','/Game/Asset/CastleofEternalMist',
       '/Game/__ExternalActors__/Asset/CastleofEternalMist','/Game/__ExternalObjects__/Asset/CastleofEternalMist']
def inside(path):return any(path==root or path.startswith(root+'/') for root in roots)
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True,include_searchable_names=True,include_soft_management_references=True,include_hard_management_references=True)
packages=[]
for root in roots:
    directory=p/'Content'/root[6:]
    if directory.exists():
        packages.extend('/Game/'+f.relative_to(p/'Content').with_suffix('').as_posix() for f in directory.rglob('*') if f.suffix in ['.uasset','.umap'])
external={}
for package in packages:
    refs=[str(v) for v in reg.get_referencers(package,options) if not inside(str(v))]
    if refs:external[package]=refs
plugin_users={};remaining_pack_references={}
for a in reg.get_assets_by_path('/Game',recursive=True):
    path=str(a.package_name)
    if inside(path):continue
    deps=[str(d) for d in reg.get_dependencies(path,options)]
    retired=[d for d in deps if inside(d)]
    if retired:remaining_pack_references[path]=retired
    matches=[d for d in deps if d.startswith(('/PCG/','/Volumetrics/','/Script/PCG'))]
    if matches:plugin_users[path]=matches
r=dict(packages=len(packages),external_referencers=external,remaining_plugin_users=plugin_users,remaining_pack_references=remaining_pack_references,roots=roots)
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.log('Retired pack audit: '+str(len(packages))+' packages; external references: '+str(len(external)))
if '-RemoveRetiredPacks' in u.SystemLibrary.get_command_line():
    assert not external,'Other project assets still reference retired packs'
    r['deletions']=[]
    # Delete through Unreal so World Partition external packages are handled by the engine.
    for root in roots:
        if not (p/'Content'/root[6:]).exists():continue
        result=u.EditorAssetLibrary.delete_directory(root)
        r['deletions'].append(dict(root=root,result=result))
    r['remaining_files']=[str(f.relative_to(p)) for root in roots for f in (p/'Content'/root[6:]).rglob('*') if f.is_file()]
    (out/'removal.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    assert not r['remaining_files'],'Unreal left files; inspect report before any cleanup'
