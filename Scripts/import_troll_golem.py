"""Audit and relocate user-supplied packs using UE; never edits binary packages."""
import json, traceback
from pathlib import Path
import unreal as u

stage = Path(u.Paths.project_dir()).resolve()
assert stage.name == 'Stage' and stage.parent.name == 'TrollGolemImport'
out = stage.parent
mode = json.loads((out/'phase.json').read_text())['mode']
E = u.EditorAssetLibrary
R = u.AssetRegistryHelpers.get_asset_registry()
R.search_all_assets(True)
roots = {'/Game/GiantGolem':'/Game/Asset/GiantGolem', '/Game/Troll_Collection':'/Game/Asset/TrollCollection'}
report = {'mode':mode}
try:
    if mode == 'audit':
        report['assets'] = []
        for root in roots:
            for data in R.get_assets_by_path(root, recursive=True):
                row = {'path':str(data.package_name), 'class':str(data.asset_class_path.asset_name)}
                if row['class'] in ['SkeletalMesh','AnimSequence','Skeleton']:
                    a=data.get_asset()
                    row['loaded']=bool(a)
                    if isinstance(a,(u.SkeletalMesh,u.AnimSequence)):
                        row['skeleton']=str(a.get_editor_property('skeleton').get_path_name())
                    if isinstance(a,u.AnimSequence):row['length']=a.get_play_length()
                report['assets'].append(row)
    elif mode == 'relocate':
        for source,target in roots.items():
            pending=[a for a in R.get_assets_by_path(source,recursive=True) if str(a.asset_class_path.asset_name)!='ObjectRedirector']
            if pending:
                if not E.does_directory_exist(target):
                    assert E.rename_directory(source,target),source
                else:
                    for a in pending:
                        old=str(a.package_name);new=target+old[len(source):]
                        if E.does_asset_exist(new):
                            report.setdefault('already_relocated',[]).append({'source':old,'loaded_source':str(u.load_asset(old).get_path_name()),'target':new})
                            continue
                        assert E.rename_asset(old,new),old
            assert E.save_directory(target,False,True),target
    elif mode == 'prepare':
        opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
        report['pose_repairs']=[]
        for name in ['Manny','Quinn']:
            old='/Game/Characters/Heroes/Mannequin/Meshes/SKM_'+name
            mesh=u.load_asset('/Game/Asset/GiantGolem/Demo/Characters/Mannequins/Meshes/SKM'+name)
            assert mesh
            for path in R.get_referencers(old,opts):
                obj=u.load_asset(str(path));assert isinstance(obj,u.PoseAsset),str(path)
                obj.set_preview_skeletal_mesh(mesh)
                u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths([obj.get_outer()],{u.SoftObjectPath(old+'.SKM_'+name):u.SoftObjectPath(mesh.get_path_name())})
                assert E.save_loaded_asset(obj,False)
                report['pose_repairs'].append(str(path))
    elif mode == 'repair':
        report['consolidated']=[]
        rows=json.loads((out/'relocate.json').read_text()).get('already_relocated',[])
        for row in rows:
            old=u.load_asset(row['source']);new=u.load_asset(row['target'])
            assert old and new,row
            if old==new:continue
            assert old.get_class()==new.get_class(),row
            E.consolidate_assets(new,[old])
            report['consolidated'].append(row['source'])
        for target in roots.values():assert E.save_directory(target,False,True)
    elif mode == 'migrate':
        destination=stage.parents[2]/'Content'
        assert (destination.parent/'Umbra.uproject').exists()
        packages=[]
        for target in [*roots.values(),'/Game/Enemies/CaveTroll']:
            assert not (destination/target[6:]).exists(),target
            packages += [str(a.package_name) for a in R.get_assets_by_path(target,recursive=True)
                         if str(a.asset_class_path.asset_name)!='ObjectRedirector']
        opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
        bad={}
        for p in packages:
            deps=[str(d) for d in R.get_dependencies(p,opts) if str(d).startswith('/Game/') and not str(d).startswith(('/Game/Asset/','/Game/Enemies/CaveTroll/','/Game/__ExternalActors__/Asset/','/Game/__ExternalObjects__/Asset/'))]
            if deps:bad[p]=deps
        report['old_root_dependencies']=bad
        assert not bad,str(bad)
        options=u.MigrationOptions()
        options.set_editor_property('prompt',False)
        options.set_editor_property('asset_conflict',u.AssetMigrationConflict.SKIP)
        u.AssetToolsHelpers.get_asset_tools().migrate_packages(packages,str(destination),options)
        report['packages']=packages
        report['missing']=[p for p in packages if not any((destination/(p[6:]+ext)).exists() for ext in ['.uasset','.umap'])]
        assert not report['missing'],report['missing']
    else:raise ValueError(mode)
    report['status']='passed'
except Exception:
    report.update(status='failed',error=traceback.format_exc())
    u.log_error(report['error'])
(out/(mode+'.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
