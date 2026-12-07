"""Capture stock Niagara loops in disposable PIE; no content assets are saved."""
raise RuntimeError('Continuous capture disabled at user request. Use open_free_fire_review.py for manual review.')
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'FreeFireReview'
out.mkdir(exist_ok=True)
root = '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/Fire/Loop/'
names = ['NS_Sub_FireSmall_Loop_001', 'NS_Sub_FireMid_Loop_001',
         'NS_Sub_FireLarge_Loop_004', 'NS_Sub_FireTorch_Loop_002']
systems = [u.load_asset(root + n) for n in names]
assert all(systems)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Asset/Fire_EXP_Vol01_Free/Map/Map_Overview')
world = editor.get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', u.GameModeBase)
# Isolate the review from the author's gallery; all changes remain in memory.
origin = u.Vector(100000, 0, 500)
cam = actors.spawn_actor_from_class(u.CameraActor, origin + u.Vector(300, -480, 260))
cam.set_actor_label('FreeFireReviewCamera')
cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(), origin + u.Vector(0, 0, 110)), False)
cam.camera_component.set_editor_property('field_of_view', 40.)
floor = actors.spawn_actor_from_class(u.StaticMeshActor, origin + u.Vector(0, 0, -12))
floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(u.Vector(80, 80, .2))
floor.static_mesh_component.set_material(0, u.load_asset('/Game/Asset/Fire_EXP_Vol01_Free/Map/M_Floor'))
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
state = 'start'
began = time.monotonic()
index = -1
component = None
report = {'systems': [], 'camera': 'fixed, FOV 40, scale 1', 'saved_assets': False}

def close_editor(dt):
    if level.is_in_play_in_editor() or time.monotonic() - closing < 2:
        return
    u.unregister_slate_post_tick_callback(close_cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def finish(error=''):
    global closing, close_cb, state
    state = 'finished'
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'capture.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if error:
        u.log_error(error)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb)
    closing = time.monotonic()
    close_cb = u.register_slate_post_tick_callback(close_editor)

def next_system():
    global index, component, stamp, last, frame
    if component:
        component.destroy_component(component)
    index += 1
    if index == len(systems):
        finish()
        return
    component = u.NiagaraFunctionLibrary.spawn_system_at_location(world, systems[index], origin)
    assert component
    stamp = u.GameplayStatics.get_time_seconds(world)
    last = -1
    frame = 0
    (out / str(index + 1)).mkdir(exist_ok=True)
    report['systems'].append({'asset': root + names[index], 'frames': []})

def tick(dt):
    global state, world, last, frame
    try:
        assert time.monotonic() - began < 300, 'capture timeout'
        if state == 'start':
            level.editor_request_begin_play()
            state = 'wait'
            return
        if state == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - began < 15:
                return
            world = editor.get_game_world()
            pc = u.GameplayStatics.get_player_controller(world, 0)
            if not pc:
                return
            camera = next(a for a in u.GameplayStatics.get_all_actors_of_class(world, u.CameraActor)
                          if a.get_actor_label() == 'FreeFireReviewCamera')
            pc.set_view_target_with_blend(camera, 0.)
            u.SystemLibrary.execute_console_command(world, 'r.EyeAdaptationQuality 0')
            u.SystemLibrary.execute_console_command(world, 't.MaxFPS 30')
            state = 'capture'
            next_system()
            return
        if state != 'capture':
            return
        elapsed = u.GameplayStatics.get_time_seconds(world) - stamp
        if elapsed < 4:
            return
        if frame >= 40:
            next_system()
            return
        if elapsed - last < .12:
            return
        last = elapsed
        path = out / str(index + 1) / ('frame_%03d.png' % frame)
        u.SystemLibrary.execute_console_command(world, 'HighResShot 960x540 filename="' + path.as_posix() + '"')
        report['systems'][-1]['frames'].append({'file': str(path), 'time': elapsed})
        frame += 1
    except Exception:
        finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
cb = u.register_slate_post_tick_callback(tick)
