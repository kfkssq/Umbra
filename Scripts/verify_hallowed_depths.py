"""Read back the migrated assets in Umbra, render both maps, and smoke-test vendor demo PIE."""
import unreal as u
import json,time,traceback
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve()
assert (project/'Umbra.uproject').exists()
out=project/'Saved/HallowedDepthsImport'
root='/Game/Asset/HallowedDepths'
main=root+'/Levels/LVL_HallowedDepths_Main'
showcase=root+'/Levels/LV_HallowedDepths_Showcase'
registry=u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
report={'result':'running','assets':[],'maps':[]}
state='audit';began=time.monotonic();stamp=began;world=None;busy=False
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error,elapsed_seconds=time.monotonic()-began)
    (out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def record_map(path):
    assert level.load_level(path)
    scene=actors.get_all_level_actors()
    camera=u.EditorLevelLibrary.get_level_viewport_camera_info()
    report['maps'].append({'path':path,'actors':len(scene),'camera_location':str(camera[0]),'camera_rotation':str(camera[1]),
                          'player_starts':[str(a.get_actor_location()) for a in scene if isinstance(a,u.PlayerStart)]})
    return scene

def screenshot(name):
    u.AutomationLibrary.take_high_res_screenshot(1440,900,str(out/(name+'.png')))

def tick(dt):
    global state,stamp,world,busy
    # Asset compilation and map loading pump Slate; nested ticks must not restart the audit.
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<600,'verification timeout '+state
        if state=='audit':
            assets=registry.get_assets_by_path(root,recursive=True)
            assert len(assets)==658,len(assets)
            options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
            missing=set();old=set();redirectors=[]
            for a in assets:
                path=str(a.package_name)
                if str(a.asset_class_path.asset_name)=='ObjectRedirector':redirectors.append(path)
                for dep in registry.get_dependencies(path,options):
                    dep=str(dep)
                    if dep.startswith('/Game/HallowedDepths/'):old.add(dep)
                    if dep.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(dep):missing.add(dep)
                obj=a.get_asset()
                assert obj,path
                row={'path':path,'class':str(a.asset_class_path.asset_name)}
                if isinstance(obj,u.StaticMesh):
                    row['simple_collision_count']=u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_simple_collision_count(obj)
                    row['material_slots']=len(obj.get_editor_property('static_materials'))
                if isinstance(obj,u.Blueprint):
                    u.BlueprintEditorLibrary.compile_blueprint(obj)
                    row['compile_status']=str(obj.get_editor_property('status'))
                    assert 'ERROR' not in row['compile_status'],path
                report['assets'].append(row)
            report.update(missing_dependencies=sorted(missing),old_root_dependencies=sorted(old),redirectors=redirectors)
            assert not missing and not old and not redirectors
            assert not u.EditorAssetLibrary.does_asset_exist(root+'/Demo/ThirdPerson/Maps/ThirdPersonMap')
            scene=record_map(showcase)
            assert len(scene)>200
            state='showcase';stamp=time.monotonic();return
        t=time.monotonic()-stamp
        if state=='showcase' and t>25:
            screenshot('showcase');state='showcase_shot';stamp=time.monotonic();return
        if state=='showcase_shot' and t>4:
            assert (out/'showcase.png').exists()
            scene=record_map(main)
            assert len(scene)>1000
            state='main';stamp=time.monotonic();return
        if state=='main' and t>25:
            screenshot('main');state='main_shot';stamp=time.monotonic();return
        if state=='main_shot' and t>4:
            assert (out/'main.png').exists()
            level.editor_request_begin_play();state='pie';stamp=time.monotonic();return
        if state=='pie' and t>15:
            assert level.is_in_play_in_editor()
            world=editor.get_game_world()
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            assert pawn,'vendor demo player missing'
            report['pie']={'pawn':pawn.get_class().get_path_name(),'location':str(pawn.get_actor_location()),'seconds':u.GameplayStatics.get_time_seconds(world)}
            assert pawn.get_actor_location().z>-10000,'pawn fell out of scene'
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'main_pie.png').as_posix()+'" -nosuffix')
            state='finish';stamp=time.monotonic();return
        if state=='finish' and t>2:
            assert (out/'main_pie.png').exists()
            finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
