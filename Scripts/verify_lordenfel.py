"""Read-only import validation and rendered gallery. Do not save author maps."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'LordenfelImport'
root='/Game/Asset/Lordenfel';main=root+'/Maps/MP_Overgrown_Ruins_01';overview=root+'/Maps/MP_Overview_Map_01'
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
r={'assets':[],'maps':[]};state='audit';started=stamp=time.monotonic();busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,seconds=time.monotonic()-started)
    (out/'verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def load(path):
    assert L.load_level(path)
    camera=E.get_level_viewport_camera_info()
    r['maps'].append(dict(path=path,actors=len(A.get_all_level_actors()),camera=str(camera)))
def tick(dt):
    global state,stamp,busy
    if busy:return
    busy=True
    try:
        assert time.monotonic()-started<900,'Timeout at '+state
        t=time.monotonic()-stamp
        if state=='audit':
            assets=registry.get_assets_by_path(root,recursive=True);assert len(assets)==832,len(assets)
            opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
            missing=set();old=set();redirects=[]
            for a in assets:
                path=str(a.package_name)
                if str(a.asset_class_path.asset_name)=='ObjectRedirector':redirects.append(path)
                for dep in registry.get_dependencies(path,opts):
                    dep=str(dep)
                    if dep.startswith('/Game/Lordenfel/'):old.add(dep)
                    if dep.startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(dep):missing.add(dep)
                obj=a.get_asset();assert obj,path
                row=dict(path=path,cls=str(a.asset_class_path.asset_name))
                if isinstance(obj,u.Blueprint):
                    u.BlueprintEditorLibrary.compile_blueprint(obj);row['status']=str(obj.get_editor_property('status'))
                    assert 'ERROR' not in row['status'],path
                r['assets'].append(row)
            r.update(missing=sorted(missing),old_root=sorted(old),redirectors=redirects)
            assert not missing and not old and not redirects
            load(overview);state='overview';stamp=time.monotonic();return
        if state=='overview' and t>30:
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'overview.png'))
            state='overview_shot';stamp=time.monotonic();return
        if state=='overview_shot' and t>4:
            assert (out/'overview.png').exists();load(main);state='main';stamp=time.monotonic();return
        if state=='main' and t>40:
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'main.png'))
            state='main_shot';stamp=time.monotonic();return
        if state=='main_shot' and t>4:
            assert (out/'main.png').exists()
            # Read back useful authored cameras and interior composition markers for later inspection.
            r['cameras']=[dict(name=a.get_actor_label(),position=str(a.get_actor_location()),rotation=str(a.get_actor_rotation())) for a in A.get_all_level_actors() if isinstance(a,u.CameraActor)]
            finish()
    except Exception:finish(traceback.format_exc())
    finally:
        busy=False
        (out/'live.json').write_text(json.dumps(dict(state=state,seconds=time.monotonic()-started)),encoding='utf8')
cb=u.register_slate_post_tick_callback(tick)
