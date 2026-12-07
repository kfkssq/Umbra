"""Repair source-only preview references, audit, then preview the imported VFX map in SIE."""
import unreal as u
from pathlib import Path
import json, time, traceback
root = Path(u.Paths.project_dir()).resolve()
assert (root/'Umbra.uproject').exists()
assert u.EditorAssetLibrary.does_directory_exist('/Game/Asset/DarkKnight01'), 'DarkKnight01 was removed by user request; this historical preview is retired.'
base='/Game/Asset/DarkKnight01/IronSpear_Content/Demo/Characters/Mannequins'
r=u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
fixed=[]
for a in r.get_assets_by_path(base+'/Rigs/Poses',recursive=True):
    if str(a.asset_class_path.asset_name) != 'PoseAsset': continue
    pose=a.get_asset()
    name='Manny' if '/Manny/' in str(a.package_name) else 'Quinn'
    pose.set_preview_skeletal_mesh(u.load_asset(base+'/Meshes/SKM_'+name))
    assert u.EditorAssetLibrary.save_loaded_asset(pose,False)
    fixed.append(str(a.package_name))
mi=u.load_asset('/Game/Asset/BlinkAndDashVFX/Materials/Shared/MI_VFX_Flare')
assert u.EditorAssetLibrary.save_loaded_asset(mi,False)
(root/'Saved/ImportDarkKnightBlink/repair.json').write_text(json.dumps({'pose_preview_meshes':fixed,'resaved_material':mi.get_path_name()},indent=2),encoding='utf8')
exec(compile((root/'Scripts/audit_dark_knight_blink.py').read_text(encoding='utf8'),'audit_dark_knight_blink.py','exec'))
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.load_level('/Game/Asset/BlinkAndDashVFX/Maps/Overview')
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'stage':0}
started=time.monotonic()
def tick(dt):
    try:
        if state['stage']==0:
            level.editor_play_simulate()
            state['stage']=1
        elif state['stage']==1 and time.monotonic()-started>35:
            state['simulating']=level.is_in_play_in_editor()
            world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
            state['niagara_actors']=len(u.GameplayStatics.get_all_actors_of_class(world,u.NiagaraActor)) if world else 0
            level.editor_request_end_play()
            state['stage']=2
        elif state['stage']==2 and not level.is_in_play_in_editor():
            mesh=u.load_asset('/Game/Asset/DarkKnight01/IronSpear_Content/Iron_Juggernaut/Meshes/SKM_LowPoly')
            u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([mesh])
            state['stage']=3
            (root/'Saved/ImportDarkKnightBlink/preview.json').write_text(json.dumps(state,indent=2),encoding='utf8')
            u.unregister_slate_post_tick_callback(handle)
            u.EditorPythonScripting.set_keep_python_script_alive(False)
    except Exception:
        state['error']=traceback.format_exc()
        (root/'Saved/ImportDarkKnightBlink/preview.json').write_text(json.dumps(state,indent=2),encoding='utf8')
        u.unregister_slate_post_tick_callback(handle)
        u.EditorPythonScripting.set_keep_python_script_alive(False)
handle=u.register_slate_post_tick_callback(tick)
