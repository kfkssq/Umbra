"""Isolated UE import for Castle of Eternal Mist, including external actor packages."""
import unreal as u,json,traceback
from pathlib import Path
stage=Path(u.Paths.project_dir()).resolve();assert stage.name in ['Stage','Recovery'] and stage.parent.name=='EternalMistImport'
out=stage.parent;source='/Game/CastleofEternalMist';target='/Game/Asset/CastleofEternalMist'
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
mode=next((v.split('=',1)[1] for v in u.SystemLibrary.get_command_line().split() if v.startswith('-EMMode=')),'audit')
r={'mode':mode};opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
try:
    root=target if mode=='migrate' else source
    assets=reg.get_assets_by_path(root,recursive=True);assert assets
    unused_broken=['Material/Functions/MF_IDMask','Material/Functions/MF_DirtGeneric','Material/Functions/MF_DetailNormal']
    if mode=='migrate':
        r['quarantined_unused_functions']=[target+'/'+p for p in unused_broken]
        for p in r['quarantined_unused_functions']:assert not reg.get_referencers(p,opts),p
        assets=[a for a in assets if str(a.package_name) not in r['quarantined_unused_functions']]
    r['inventory']=[dict(package=str(a.package_name),cls=str(a.asset_class_path.asset_name)) for a in assets]
    packages={str(a.package_name) for a in assets};deps=set()
    for p in packages:deps.update(str(d) for d in reg.get_dependencies(p,opts))
    r['external_dependencies']=sorted(deps-packages)
    def exists(p):
        # OFPA packages intentionally do not expose ordinary Content Browser assets.
        if p.startswith(('/Game/__ExternalActors__/','/Game/__ExternalObjects__/')):
            return (stage/'Content'/(p[6:]+'.uasset')).is_file()
        return u.EditorAssetLibrary.does_asset_exist(p)
    r['missing_game_dependencies']=[p for p in r['external_dependencies'] if p.startswith('/Game/') and not exists(p)]
    r['missing_referencers']={p:[str(x) for x in reg.get_referencers(p,opts)] for p in r['missing_game_dependencies']}
    if mode in ['relocate','relocate_remaining']:
        for p,refs in r['missing_referencers'].items():assert all(ref in [source+'/'+s for s in unused_broken] for ref in refs),(p,refs)
    elif mode not in ['audit','diagnose','prepare']:assert not r['missing_game_dependencies'],'Missing dependencies: '+str(r['missing_game_dependencies'][:20])
    if mode=='audit':
        r['blueprints']=[]
        for a in assets:
            if str(a.asset_class_path.asset_name) in ['Blueprint','WidgetBlueprint','AnimBlueprint','PCGBlueprintElement']:
                obj=a.get_asset();assert obj,str(a.package_name)
                cls=obj.generated_class();cdo=u.get_default_object(cls) if cls else None
                r['blueprints'].append(dict(path=str(a.package_name),generated_class=str(cls.get_path_name()) if cls else 'None',character=isinstance(cdo,u.Character),pawn=isinstance(cdo,u.Pawn),game_mode=isinstance(cdo,u.GameModeBase)))
        L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
        r['maps']=[]
        for path in [source+'/Maps/CastleofEternalMist_Day',source+'/BP/PackedLevels/PL_Crypt',source+'/Maps/Overview']:
            assert L.load_level(path),path
            world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();scene=list(A.get_all_level_actors())
            classes={}
            for a in scene:classes[a.get_class().get_name()]=classes.get(a.get_class().get_name(),0)+1
            r['maps'].append(dict(path=path,actors=len(scene),classes=classes,game_mode=str(world.get_world_settings().get_editor_property('default_game_mode')),
                markers=[dict(name=a.get_actor_label(),cls=a.get_class().get_name(),pos=str(a.get_actor_location())) for a in scene if isinstance(a,(u.PlayerStart,u.NavMeshBoundsVolume,u.RecastNavMesh))]))
    elif mode=='diagnose':
        hard=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=False)
        r['reference_chains']={}
        for p in r['missing_game_dependencies']:
            rows=[]
            for ref in reg.get_referencers(p,opts):
                ref=str(ref);rows.append(dict(ref=ref,hard=p in [str(x) for x in reg.get_dependencies(ref,hard)],used_by=[str(x) for x in reg.get_referencers(ref,opts)]))
            r['reference_chains'][p]=rows
    elif mode=='prepare':
        r['pose_repairs']=[]
        for name in ['Manny','Quinn']:
            old='/Game/Characters/Heroes/Mannequin/Meshes/SKM_'+name
            mesh=u.load_asset(source+'/Demo/Characters/Mannequins/Meshes/SKM_'+name);assert mesh
            for path in reg.get_referencers(old,opts):
                obj=u.load_asset(str(path));assert isinstance(obj,u.PoseAsset),str(path)
                obj.set_preview_skeletal_mesh(mesh)
                u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths([obj.get_outer()],{u.SoftObjectPath(old+'.SKM_'+name):u.SoftObjectPath(mesh.get_path_name())})
                assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
                r['pose_repairs'].append(str(path))
        # Missing soft texture is only an authoring utility reference-map preview.
        old='/Game/MSPresets/MS_Foliage_Material_LATEST/AssetZooMaterials/T_FloorGrid'
        grid=u.load_asset('/Engine/EngineResources/DefaultTexture');assert grid
        for path in reg.get_referencers(old,opts):
            assert str(path)==source+'/PCG/Utilities/ActorTagger/MI_FloorGrid_00',str(path)
            obj=u.load_asset(str(path))
            u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths([obj.get_outer()],{u.SoftObjectPath(old+'.T_FloorGrid'):u.SoftObjectPath(grid.get_path_name())})
            assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
            r['utility_preview_repair']=str(path)
    elif mode=='relocate':
        assert not any(str(a.asset_class_path.asset_name)=='World' for a in assets),'Use WorldPartitionRenameDuplicateBuilder for worlds before relocating remaining assets'
        assert not reg.get_assets_by_path(target,recursive=True)
        assert u.EditorAssetLibrary.rename_directory(source,target)
        assert u.EditorAssetLibrary.save_directory(target,False,True)
    elif mode=='relocate_remaining':
        assert stage.name=='Recovery'
        moves=[]
        for a in assets:
            if str(a.asset_class_path.asset_name)=='ObjectRedirector':continue
            path=str(a.package_name);newpath=path.replace(source,target,1)
            assert not u.EditorAssetLibrary.does_asset_exist(newpath),newpath
            obj=a.get_asset();assert obj,path
            moves.append(u.AssetRenameData(obj,newpath.rsplit('/',1)[0],newpath.rsplit('/',1)[1]))
        r['remaining_move_count']=len(moves)
        assert u.AssetToolsHelpers.get_asset_tools().rename_assets(moves)
    elif mode=='migrate':
        # UE may preserve external-package paths on moved worlds. Migrate those
        # dependencies as authored by UE; never rename OFPA files manually.
        assert not any(p.startswith(source+'/') for p in r['external_dependencies']),'Old asset roots remain'
        assert not any(str(a.asset_class_path.asset_name)=='ObjectRedirector' for a in assets)
        destination=stage.parents[2]/'Content';assert (destination.parent/'Umbra.uproject').exists()
        if stage.name=='Recovery':
            baseline=json.loads((out/'content-before.json').read_text(encoding='utf-8-sig'))
            assert not any('castleofeternalmist' in str(row).lower() for row in baseline),'Pack existed before this import'
            L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
            assert L.load_level(target+'/Maps/CastleofEternalMist_Day')
            r['pre_migrate_main_actors']=len(A.get_all_level_actors());assert r['pre_migrate_main_actors']==7181,r['pre_migrate_main_actors']
        else:assert not (destination/'Asset/CastleofEternalMist').exists(),'Destination exists'
        options=u.MigrationOptions();options.set_editor_property('prompt',False);options.set_editor_property('asset_conflict',u.AssetMigrationConflict.OVERWRITE if stage.name=='Recovery' else u.AssetMigrationConflict.SKIP)
        u.AssetToolsHelpers.get_asset_tools().migrate_packages(sorted(packages),str(destination),options)
        missing=[]
        for a in assets:
            ext='.umap' if str(a.asset_class_path.asset_name)=='World' else '.uasset'
            if not (destination/(str(a.package_name)[6:]+ext)).exists():missing.append(str(a.package_name))
        assert not missing,str(missing)
        r['destination']=str(destination)
    else:raise ValueError(mode)
    r.update(result='passed',count=len(packages))
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/(('Recovery-' if stage.name=='Recovery' else '')+mode+'.json')).write_text(json.dumps(r,indent=2),encoding='utf8')
