"""Explicit Coloso-only removal through UE Editor; backups remain under Saved."""
import unreal as u
import json, pathlib, shutil, datetime
root=pathlib.Path(u.Paths.project_dir()).resolve()
out=root/'Saved/VFXImport'
backup=out/('BeforeRemoveColoso-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
packages={str(a.package_name) for a in r.get_assets_by_path('/Game/Coloso',recursive=True)}
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
allowed='/Game/Skills/Greystone/DA_StoneRecovery'
for p in packages:
    assert all(str(x) in packages or str(x)==allowed for x in (r.get_referencers(p,options) or [])),p
source=root/'Content/Coloso'
if source.exists():shutil.copytree(source,backup/'Coloso')
source=root/'Content/Skills/Greystone/DA_StoneRecovery.uasset'
target=backup/'Skills/Greystone/DA_StoneRecovery.uasset'
target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
d=u.load_asset(allowed);assert d
fx=d.get_editor_property('recovery_ascend_niagara')
if fx and fx.get_path_name().startswith('/Game/Coloso/'):
    d.set_editor_property('recovery_ascend_niagara',None)
    d.set_editor_property('description','上指后消失，从高空坠回原地；落地时吼叫、震击周围敌人并恢复生命。')
    assert u.EditorAssetLibrary.save_loaded_asset(d,False)
if packages:assert u.EditorAssetLibrary.delete_directory('/Game/Coloso')
r.scan_paths_synchronous(['/Game'],True)
remaining=[str(a.package_name) for a in r.get_assets_by_path('/Game/Coloso',recursive=True)]
refs={p:[str(x) for x in (r.get_referencers(p,options) or []) if str(x) not in packages] for p in packages}
refs={p:v for p,v in refs.items() if v}
(out/'remove-coloso-result.json').write_text(json.dumps({'deleted_count':len(packages),'remaining':remaining,'remaining_references':refs,'backup':str(backup)},indent=2))
assert not remaining and not refs,(remaining,refs)
u.log('COLOSO_REMOVAL_COMPLETE')

