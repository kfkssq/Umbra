"""Open a persistent, isolated live-RT lighting workbench. Never reset authored rigs."""
import unreal as u
import json, time, traceback, struct, zlib
from pathlib import Path

ROOT = '/Game/Characters/Rogue/UI'
MAP = '/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench'
out = Path(u.Paths.project_saved_dir()) / 'RogueStudioWorkbench'
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not level.is_in_play_in_editor()
exists = u.EditorAssetLibrary.does_asset_exist(MAP)
assert level.load_level(MAP) if exists else level.new_level(MAP)
rigs, targets = [], []
for i, name in enumerate(('Portrait', 'FullBody')):
    label = 'Tune_Rogue_' + name
    found = [a for a in actors.get_all_level_actors() if a.get_actor_label() == label]
    assert len(found) <= 1
    bp = u.load_asset(ROOT + '/BP_Rogue' + name + 'Studio')
    assert bp
    actor = found[0] if found else actors.spawn_actor_from_class(bp.generated_class(), u.Vector(0, i * 3000, 0))
    actor.set_actor_label(label)
    path = ROOT + '/Debug/RT_Rogue' + name + '_Debug'
    rt = u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.EditorAssetLibrary.duplicate_asset(ROOT + '/RT_Rogue' + name, path)
    assert rt
    assert u.EditorAssetLibrary.save_loaded_asset(rt, False)
    capture = actor.get_component_by_class(u.SceneCaptureComponent2D)
    capture.set_editor_properties(dict(texture_target=rt, capture_every_frame=True, capture_on_movement=True,
        primitive_render_mode=u.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES))
    capture.clear_show_only_components()
    mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
    mesh.set_editor_properties(dict(visible=True, hidden_in_game=False, visible_in_scene_capture_only=False))
    mesh.set_update_animation_in_editor(True)
    actor.set_actor_hidden_in_game(False)
    capture.capture_scene()
    rigs.append(actor)
    targets.append(rt)
assert level.save_current_level()
level.editor_set_viewport_realtime(True)
level.set_level_viewport_camera_info(u.Vector(500, -420, 250), u.Rotator(pitch=-12, yaw=140), level.get_active_viewport_config_key())
actors.set_selected_level_actors([rigs[0]])
verify_only = '-WorkbenchVerify' in u.SystemLibrary.get_command_line()
if not verify_only:
    u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets(targets)
report = {'map': MAP, 'rigs': [a.get_actor_label() for a in rigs], 'targets': [r.get_path_name() for r in targets],
          'production_blueprints_modified': False, 'production_render_targets_modified': False, 'checks': []}
start = time.monotonic()
busy = False
refreshed = False

def png(rt, name):
    pixels = u.RenderingLibrary.read_render_target(editor.get_editor_world(), rt, False)
    if isinstance(pixels, tuple):
        pixels = next(x for x in pixels if not isinstance(x, bool))
    w, h = rt.size_x, rt.size_y
    assert len(pixels) == w * h
    rgb = bytes(v for p in pixels for v in (p.r, p.g, p.b))
    def chunk(k, b):
        return struct.pack('>I', len(b)) + k + b + struct.pack('>I', zlib.crc32(k + b) & 0xffffffff)
    rows = b''.join(b'\0' + rgb[y*w*3:(y+1)*w*3] for y in range(h))
    (out / (name + '.png')).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    report[name + '_pixel_max'] = max(rgb)
    assert sum(v > 16 for v in rgb) > len(rgb) * .005, name + ' blank/dark'
    report['checks'].append(name + ' nonblank actual RT pixels')

def verify(dt):
    global busy, refreshed, start
    if busy or time.monotonic() - start < 12:
        return
    busy = True
    try:
        if not refreshed:
            report['components'] = []
            for actor in rigs:
                for component in actor.get_components_by_class(u.SceneComponent):
                    data = {'actor': actor.get_actor_label(), 'component': component.get_name(), 'class': component.get_class().get_name(), 'world': str(component.get_world_transform())}
                    for key in ('visible', 'hidden_in_game', 'visible_in_scene_capture_only', 'intensity', 'light_color', 'lighting_channels', 'render_in_main_pass', 'skeletal_mesh_asset', 'texture_target', 'fov_angle', 'primitive_render_mode', 'show_only_components', 'capture_source'):
                        try: data[key] = str(component.get_editor_property(key))
                        except Exception: pass
                    report['components'].append(data)
                actor.get_component_by_class(u.SceneCaptureComponent2D).capture_scene()
            refreshed = True
            start = time.monotonic() - 10
            busy = False
            return
        for rt, name in zip(targets, ('Portrait', 'FullBody')):
            png(rt, name)
        report['result'] = 'passed'
    except Exception:
        report['result'] = 'failed'
        report['error'] = traceback.format_exc()
    finally:
        if not busy:
            return
        (out / 'verification.json').write_text(json.dumps(report, indent=2), encoding='utf8')
        u.unregister_slate_post_tick_callback(handle)
        u.log('ROGUE_WORKBENCH_READY ' + report['result'])
        if verify_only:
            u.EditorPythonScripting.set_keep_python_script_alive(False)
            u.SystemLibrary.quit_editor()

if verify_only:
    u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(verify)
