"""UE-only audit/relocation/migration of the supplied archive in an isolated Stage project.

Run with -HDMode=audit, prepare, relocate or migrate. Production validation is separate.
"""
import unreal as u
import json,traceback
from pathlib import Path

stage=Path(u.Paths.project_dir()).resolve()
assert stage.name=='Stage' and stage.parent.name=='HallowedDepthsImport'
out=stage.parent
source='/Game/HallowedDepths'
target='/Game/Asset/HallowedDepths'
registry=u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
mode=next((part.split('=',1)[1] for part in u.SystemLibrary.get_command_line().split() if part.startswith('-HDMode=')),'audit')
report={'mode':mode,'result':'running'}
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
try:
    root=source if mode in ['audit','prepare','relocate'] else target
    assets=registry.get_assets_by_path(root,recursive=True)
    if mode=='migrate':
        # The supplied archive omitted this World Partition demo's external actor package.
        assets=[a for a in assets if str(a.package_name)!=target+'/Demo/ThirdPerson/Maps/ThirdPersonMap']
    report['inventory']=[{'package':str(a.package_name),'class':str(a.asset_class_path.asset_name)} for a in assets]
    packages={str(a.package_name) for a in assets}
    assert len(packages)==(658 if mode=='migrate' else 659), 'Unexpected package count '+str(len(packages))
    dependencies=set()
    for package in packages:dependencies.update(str(p) for p in registry.get_dependencies(package,options))
    external=sorted(dependencies-packages)
    report['external_dependencies']=external
    report['missing_game_dependencies']=[p for p in external if p.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(p)]
    report['missing_referencers']={p:[str(r) for r in registry.get_referencers(p,options)] for p in report['missing_game_dependencies']}
    if mode=='relocate':
        assert all(p.startswith('/Game/__ExternalActors__/HallowedDepths/Demo/ThirdPerson/') for p in report['missing_game_dependencies'])
    if mode=='migrate':assert not report['missing_game_dependencies'],str(report['missing_game_dependencies'])
    if mode=='audit':
        report['loaded_maps']=[]
        level=u.get_editor_subsystem(u.LevelEditorSubsystem)
        for a in assets:
            if str(a.asset_class_path.asset_name)=='World':
                package=str(a.package_name)
                assert level.load_level(package), package
                world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
                report['loaded_maps'].append({'package':package,'actors':len(u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()),'game_mode':str(world.get_world_settings().get_editor_property('default_game_mode'))})
    elif mode=='prepare':
        report['preview_repairs']=[]
        for name in ['Manny','Quinn']:
            old='/Game/Characters/Heroes/Mannequin/Meshes/SKM_'+name
            mesh=u.load_asset(source+'/Demo/Characters/Mannequins/Meshes/SKM_'+name)
            assert mesh
            for path in registry.get_referencers(old,options):
                obj=u.load_asset(str(path))
                assert isinstance(obj,u.PoseAsset),str(path)
                obj.set_preview_skeletal_mesh(mesh)
                # Also remap the authored soft retarget-source reference; preview alone is insufficient.
                u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths(
                    [obj.get_outer()],{u.SoftObjectPath(old+'.SKM_'+name):u.SoftObjectPath(mesh.get_path_name())})
                assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
                report['preview_repairs'].append(str(path))
        assert len(report['preview_repairs'])==17
    elif mode=='relocate':
        assert not registry.get_assets_by_path(target,recursive=True), 'Destination already has assets'
        assert u.EditorAssetLibrary.rename_directory(source,target)
        assert u.EditorAssetLibrary.save_directory(target,False,True)
        report['relocated_to']=target
    elif mode=='migrate':
        destination=stage.parents[2]/'Content'
        assert (destination.parent/'Umbra.uproject').exists()
        assert not (destination/'Asset/HallowedDepths').exists(), 'Do not overwrite existing assets'
        redirects=[p for p in external if p.startswith(source+'/')]
        assert not redirects,'Old-root dependencies remain: '+str(redirects)
        migration=u.MigrationOptions()
        migration.set_editor_property('prompt',False)
        migration.set_editor_property('asset_conflict',u.AssetMigrationConflict.SKIP)
        u.AssetToolsHelpers.get_asset_tools().migrate_packages(sorted(packages),str(destination),migration)
        missing=[]
        for a in assets:
            extension='.umap' if str(a.asset_class_path.asset_name)=='World' else '.uasset'
            if not (destination/(str(a.package_name)[6:]+extension)).exists():missing.append(str(a.package_name))
        assert not missing,str(missing)
        report['destination']=str(destination)
    else:raise ValueError(mode)
    report['result']='passed'
except Exception:
    report.update(result='failed',error=traceback.format_exc())
    u.log_error(report['error'])
(out/(mode+'.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
