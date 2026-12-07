"""Stage, audit, relocate and migrate THE DUNGEONS using UE 5.8 asset APIs."""
import unreal as u,json,traceback,re
from pathlib import Path
from collections import Counter
p=Path(u.Paths.project_dir()).resolve()
src='/Game/TheDungeons_MGS';dst='/Game/Asset/TheDungeons_MGS'
mode=next((s.split('=',1)[1] for s in u.SystemLibrary.get_command_line().split() if s.startswith('-TDMode=')),'audit')
assert (p.name=='Stage' and p.parent.name=='TheDungeonsImport') or (mode=='final' and (p/'Umbra.uproject').is_file())
out=p/'Saved/TheDungeonsImport' if mode=='final' else p.parent
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
r={'mode':mode};root=dst if mode in ['check','migrate','final','streaming','restore_streaming'] else src
try:
    assets=reg.get_assets_by_path(root,recursive=True);assert assets
    quarantine=root+'/Library_Meshingun/Showcase_Meshingun/Photoshoot/Structure/LS_PhotoShoot_Sequence'
    if mode=='migrate':
        assert not reg.get_referencers(quarantine,opts)
        assets=[a for a in assets if str(a.package_name)!=quarantine]
        r['excluded_unused_sequence']=quarantine
    packages={str(a.package_name) for a in assets}
    r['inventory']=[dict(path=str(a.package_name),cls=str(a.asset_class_path.asset_name)) for a in assets]
    deps={str(d) for path in packages for d in reg.get_dependencies(path,opts)}
    r['outside_dependencies']=sorted(deps-packages)
    def exists(path):return any((p/'Content'/(path[6:]+ext)).is_file() for ext in ['.uasset','.umap'])
    r['missing']={d:[str(v) for v in reg.get_referencers(d,opts)] for d in sorted(deps) if d.startswith('/Game/') and not exists(d)}
    r['counts']=dict(Counter(str(a.asset_class_path.asset_name) for a in assets))
    if mode=='restore_streaming':
        L=u.get_editor_subsystem(u.LevelEditorSubsystem)
        assert L.load_level(root+'/Environments/Map/LV_Dungeon_Main')
        world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        original=json.loads((out/'original-streaming.json').read_text(encoding='utf8'))
        r['restored']=[]
        for row in original['streaming']:
            if row['object']=='None':continue
            assert row['cls']=='LevelStreamingAlwaysLoaded'
            name=row['name'];assert not u.GameplayStatics.get_streaming_level(world,name)
            path=root+('/Cinematic/Map/' if name=='LV_Cinematic' else '/Environments/Map/SubParts/')+name
            s=u.EditorLevelUtils.add_level_to_world(world,path,u.LevelStreamingAlwaysLoaded);assert s
            color=[float(v) for v in re.findall(r'[rgba]: ([0-9.]+)',row['properties']['level_color'])]
            s.set_editor_property('level_color',u.LinearColor(*color))
            s.set_editor_property('should_be_visible',True)
            r['restored'].append(path)
        assert u.EditorAssetLibrary.save_loaded_asset(world,False)
    elif mode=='streaming':
        L=u.get_editor_subsystem(u.LevelEditorSubsystem)
        assert L.load_level(root+'/Environments/Map/LV_Dungeon_Main')
        world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        r['streaming']=[]
        for name in ['SubPart_00','SubPart_01','SubPart_02','SubPart_03','SubPart_Cinematics','SubPart_Lighting','LV_Cinematic']:
            s=u.GameplayStatics.get_streaming_level(world,name)
            r['streaming'].append(dict(name=name,object=str(s),properties={v:str(s.get_editor_property(v)) for v in ['world_asset','should_be_visible_in_editor','level_transform']} if s else {}))
    elif mode=='prepare':
        r['repairs']=[]
        for old,refs in r['missing'].items():
            if old.startswith('/Game/ThirdParty/Meshingun/Dungeon/'):
                new=old.replace('/Game/ThirdParty/Meshingun/Dungeon',src,1)
            elif old.startswith('/Game/MeshingunStarterPack/'):
                new=src+'/Environments/Map/Overview/LV_Overview'
            else:
                assert old=='/Game/Hospital_Meshingun/Environment/Map/MainMap' and refs==[quarantine]
                assert not reg.get_referencers(quarantine,opts)
                continue
            assert exists(new),new
            for ref in refs:
                obj=u.load_asset(ref);assert obj
                mapping={u.SoftObjectPath(old+'.'+old.rsplit('/',1)[1]):u.SoftObjectPath(new+'.'+new.rsplit('/',1)[1])}
                u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths([obj.get_outer()],mapping)
                assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
                r['repairs'].append(dict(asset=ref,old=old,new=new))
    elif mode=='diagnose':
        hard=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=False)
        r['missing_chains']={d:[dict(path=ref,hard=d in [str(x) for x in reg.get_dependencies(ref,hard)],users=[str(x) for x in reg.get_referencers(ref,opts)]) for ref in refs] for d,refs in r['missing'].items()}
        r['external_maps']=[dict(path=str(a.package_name),external_files=sum(1 for _ in (p/'Content/__ExternalActors__'/str(a.package_name)[6:]).rglob('*.uasset'))) for a in assets if str(a.asset_class_path.asset_name)=='World']
    elif mode in ['audit','check','final']:
        r['maps']=[];L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
        for suffix in ['/Environments/Map/LV_Dungeon_Main','/Environments/Map/SubParts/SubPart_00','/Environments/Map/Overview/LV_Overview']:
            path=root+suffix;assert L.load_level(path)
            world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();scene=list(A.get_all_level_actors())
            r['maps'].append(dict(path=path,actors=len(scene),classes=dict(Counter(a.get_class().get_name() for a in scene)),
                levels=[level.get_path_name() for level in u.EditorLevelUtils.get_levels(world)],
                game_mode=str(world.get_world_settings().get_editor_property('default_game_mode')),
                markers=[dict(name=a.get_actor_label(),cls=a.get_class().get_name(),position=str(a.get_actor_location())) for a in scene if isinstance(a,(u.PlayerStart,u.NavMeshBoundsVolume,u.RecastNavMesh))]))
        if mode in ['check','final']:
            before=json.loads((out/'audit.json').read_text(encoding='utf8'))
            assert [x['actors'] for x in r['maps']]==[x['actors'] for x in before['maps']],'Scene actor counts changed'
            r['internalized_modules']=[]
            for name,minimum in [('TombWall_02_01',72),('TombWall_03_03',22)]:
                assert L.load_level(root+'/Environments/Assets/Mesh/Structures/Assembelies/'+name)
                count=len(A.get_all_level_actors());assert count>=minimum,(name,count)
                r['internalized_modules'].append(dict(name=name,actors=count))
        if mode=='final':
            assert not r['missing'],r['missing']
            assert not any(d.startswith(src+'/') for d in deps)
            r['loaded']=0;r['blueprints_compiled']=0
            for a in assets:
                obj=a.get_asset();assert obj,str(a.package_name)
                r['loaded']+=1
                if isinstance(obj,u.Blueprint):
                    u.BlueprintEditorLibrary.compile_blueprint(obj)
                    assert 'ERROR' not in str(obj.get_editor_property('status')),str(a.package_name)
                    r['blueprints_compiled']+=1
    elif mode=='relocate':
        assert all(refs==[quarantine] for refs in r['missing'].values()),r['missing']
        moves=[]
        for a in assets:
            if str(a.asset_class_path.asset_name)=='ObjectRedirector':continue
            path=str(a.package_name)
            if any((p/'Content/__ExternalActors__'/path[6:]).rglob('*.uasset')):
                conversion=out/('Internal-'+path.rsplit('/',1)[1]+'.log')
                assert conversion.is_file() and 'Conversion took' in conversion.read_text(encoding='utf8'), 'Convert external actors to internal packaging first'
            newpath=path.replace(src,dst,1);assert not u.EditorAssetLibrary.does_asset_exist(newpath)
            obj=a.get_asset();assert obj,path
            moves.append(u.AssetRenameData(obj,newpath.rsplit('/',1)[0],newpath.rsplit('/',1)[1]))
        assert u.AssetToolsHelpers.get_asset_tools().rename_assets(moves)
        assert u.EditorAssetLibrary.save_directory(dst,False,True)
    elif mode=='migrate':
        assert not r['missing'],r['missing']
        assert not any(d.startswith(src+'/') for d in deps)
        assert not any(str(a.asset_class_path.asset_name)=='ObjectRedirector' for a in assets)
        check=json.loads((out/'check.json').read_text(encoding='utf8'));assert check['result']=='passed'
        destination=p.parents[2]/'Content';assert (destination.parent/'Umbra.uproject').is_file()
        assert not (destination/'Asset/TheDungeons_MGS').exists(),'Do not overwrite existing content'
        options=u.MigrationOptions();options.set_editor_property('prompt',False);options.set_editor_property('asset_conflict',u.AssetMigrationConflict.SKIP)
        u.AssetToolsHelpers.get_asset_tools().migrate_packages(sorted(packages),str(destination),options)
        absent=[str(a.package_name) for a in assets if not (destination/(str(a.package_name)[6:]+('.umap' if str(a.asset_class_path.asset_name)=='World' else '.uasset'))).is_file()]
        assert not absent,absent
    else:raise ValueError(mode)
    r.update(result='passed',count=len(packages))
except Exception:
    r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/(mode+'.json')).write_text(json.dumps(r,indent=2),encoding='utf8')
