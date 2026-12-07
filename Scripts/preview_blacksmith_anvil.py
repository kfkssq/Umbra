"""Author an isolated preview map and verify the imported prop in PIE."""
import unreal as u
import runpy, time, json, traceback
from pathlib import Path
root = Path(u.Paths.project_dir()).resolve()
runpy.run_path(str(root / 'Scripts/import_blacksmith_anvil.py'))
out = root / 'Saved/BlacksmithAnvil'
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
path = '/Game/Maps/Validation/L_BlacksmithAnvil_Preview'
if u.EditorAssetLibrary.does_asset_exist(path):
    level.load_level(path)
else:
    level.new_level(path)
    mesh = u.load_asset('/Game/Asset/QuixelBlacksmithAnvil/Blacksmith_Anvil_tmgtaedfa_Mid')
    prop = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector())
    prop.set_actor_label('Blacksmith Anvil - Quixel')
    comp = prop.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')
    bounds = mesh.get_bounds()
    prop.set_actor_location(u.Vector(0,0,bounds.box_extent.z-bounds.origin.z), False, True)
    floor = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(0,0,-10))
    floor.set_actor_label('Preview floor')
    floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
    floor.set_actor_scale3d(u.Vector(8,8,.2))
    light = actors.spawn_actor_from_class(u.DirectionalLight, u.Vector(0,0,300), u.Rotator(-45,-35,0))
    light.light_component.set_intensity(4)
    fill = actors.spawn_actor_from_class(u.PointLight, u.Vector(100,120,160))
    fill.light_component.set_intensity(2000)
    fill.light_component.set_editor_property('attenuation_radius', 600)
    cam = actors.spawn_actor_from_class(u.CameraActor, u.Vector(150,-170,130), u.Rotator(-24,132,0))
    cam.set_actor_label('Anvil Preview Camera')
    cam.set_editor_property('auto_activate_for_player', u.AutoReceiveInput.PLAYER0)
    editor.get_editor_world().get_world_settings().set_editor_property('default_game_mode', u.GameModeBase)
    level.save_current_level()
editor.set_level_viewport_camera_info(u.Vector(150,-170,130),u.Rotator(-24,132,0))
state={'stage':'start'}
started=time.monotonic()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    try:
        elapsed=time.monotonic()-started
        if elapsed>90: raise RuntimeError('PIE timeout')
        if state['stage']=='start' and elapsed>5:
            level.editor_request_begin_play();state['stage']='play'
        elif state['stage']=='play' and elapsed>18 and level.is_in_play_in_editor():
            world=editor.get_game_world()
            found=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor)
                if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()=='Blacksmith_Anvil_tmgtaedfa_Mid']
            assert len(found)==1, 'Expected one anvil in PIE'
            comp=found[0].static_mesh_component
            assert str(comp.get_collision_profile_name())=='BlockAll'
            assert comp.get_material(0).get_name()=='M_BlacksmithAnvil'
            state.update(result='passed',mesh=comp.static_mesh.get_path_name(),collision=str(comp.get_collision_profile_name()),bounds=str(found[0].get_actor_bounds(False)))
            level.editor_request_end_play()
            (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
            u.unregister_slate_post_tick_callback(handle)
            # Leave the editor open on the preview for visual review.
            u.log('ANVIL_PIE_PASS')
    except Exception:
        state.update(result='failed',error=traceback.format_exc())
        (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
        u.unregister_slate_post_tick_callback(handle)
        u.EditorPythonScripting.set_keep_python_script_alive(False)
handle=u.register_slate_post_tick_callback(tick)
