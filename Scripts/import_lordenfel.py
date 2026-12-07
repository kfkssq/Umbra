"""Audit, relocate and migrate Lordenfel using UE APIs in an isolated project."""
import unreal as u,json,traceback
from pathlib import Path
stage=Path(u.Paths.project_dir()).resolve()
assert stage.name=='Stage' and stage.parent.name=='LordenfelImport'
out=stage.parent
source='/Game/Lordenfel';target='/Game/Asset/Lordenfel'
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
mode=next((p.split('=',1)[1] for p in u.SystemLibrary.get_command_line().split() if p.startswith('-LFMode=')),'audit')
r={'mode':mode};opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
try:
    root=target if mode=='migrate' else source
    assets=registry.get_assets_by_path(root,recursive=True)
    packages={str(a.package_name) for a in assets};assert packages
    r['inventory']=[dict(package=str(a.package_name),cls=str(a.asset_class_path.asset_name)) for a in assets]
    deps=set()
    for p in packages:deps.update(str(d) for d in registry.get_dependencies(p,opts))
    r['external_dependencies']=sorted(deps-packages)
    r['missing_game_dependencies']=[p for p in r['external_dependencies'] if p.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(p)]
    r['missing_referencers']={p:[str(v) for v in registry.get_referencers(p,opts)] for p in r['missing_game_dependencies']}
    assert not r['missing_game_dependencies'],str(r['missing_game_dependencies'])
    if mode=='audit':
        r['maps']=[];L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
        for a in assets:
            if str(a.asset_class_path.asset_name)!='World':continue
            path=str(a.package_name);assert L.load_level(path)
            world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
            r['maps'].append(dict(path=path,actors=len(A.get_all_level_actors()),game_mode=str(world.get_world_settings().get_editor_property('default_game_mode')),starts=[str(v.get_actor_location()) for v in A.get_all_level_actors() if isinstance(v,u.PlayerStart)]))
    elif mode=='relocate':
        assert not registry.get_assets_by_path(target,recursive=True)
        assert u.EditorAssetLibrary.rename_directory(source,target)
        assert u.EditorAssetLibrary.save_directory(target,False,True)
    elif mode=='migrate':
        assert not any(p.startswith(source+'/') for p in r['external_dependencies']),'Old root remains'
        assert not any(str(a.asset_class_path.asset_name)=='ObjectRedirector' for a in assets),'Redirectors remain'
        destination=stage.parents[2]/'Content';assert (destination.parent/'Umbra.uproject').exists()
        assert not (destination/'Asset/Lordenfel').exists(),'Refusing to overwrite destination'
        options=u.MigrationOptions();options.set_editor_property('prompt',False);options.set_editor_property('asset_conflict',u.AssetMigrationConflict.SKIP)
        u.AssetToolsHelpers.get_asset_tools().migrate_packages(sorted(packages),str(destination),options)
        missing=[]
        for a in assets:
            suffix='.umap' if str(a.asset_class_path.asset_name)=='World' else '.uasset'
            if not (destination/(str(a.package_name)[6:]+suffix)).exists():missing.append(str(a.package_name))
        assert not missing,str(missing)
        r['destination']=str(destination)
    else:raise ValueError(mode)
    r.update(result='passed',count=len(packages))
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/(mode+'.json')).write_text(json.dumps(r,indent=2),encoding='utf8')
