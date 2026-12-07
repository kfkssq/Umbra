"""Read-only PIE comparison of Greystone and Sparrow presentation; no asset saves."""
import unreal as u
import json, time, traceback
from pathlib import Path

hero = 'Sparrow' if '-PreviewSparrow' in u.SystemLibrary.get_command_line() else 'Greystone'
trials = '-PreviewTrials' in u.SystemLibrary.get_command_line()
out = Path(u.Paths.project_saved_dir()).resolve() / 'RogueParityRepair/Baseline' / (hero + ('Trials' if trials else ''))
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype' if hero == 'Sparrow' else '/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
start = stamp = time.monotonic()
stage = 0
report = {'hero': hero, 'asset_writes': False, 'frames': []}
reference_target = u.load_asset('/Game/UI/HeroPortrait/RT_CharacterFullBody')
report['greystone_target_size'] = [reference_target.size_x, reference_target.size_y]

def capture(label):
    world = editor.get_game_world()
    rows = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        cc = actor.get_component_by_class(u.SceneCaptureComponent2D)
        if not cc:
            continue
        row = {'actor': actor.get_path_name(), 'class': actor.get_class().get_path_name(), 'components': []}
        for c in actor.get_components_by_class(u.ActorComponent):
            data = {'name': c.get_name(), 'class': c.get_class().get_name()}
            for p in ['skeletal_mesh_asset', 'animation_data', 'animation_mode', 'anim_class', 'override_materials',
                      'relative_location', 'relative_rotation', 'relative_scale3d', 'texture_target', 'fov_angle',
                      'intensity', 'light_color', 'show_flag_settings', 'capture_source', 'primitive_render_mode',
                      'capture_every_frame', 'visible']:
                try: data[p] = str(c.get_editor_property(p))
                except Exception: pass
            if isinstance(c, u.SkeletalMeshComponent):
                data['head'] = str(c.get_socket_transform('head', u.RelativeTransformSpace.RTS_COMPONENT))
            if isinstance(c, u.SceneCaptureComponent2D) and c.texture_target:
                data['target_size'] = [c.texture_target.size_x, c.texture_target.size_y]
            row['components'].append(data)
        rows.append(row)
    report['frames'].append({'label': label, 'rigs': rows})
    u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / (label + '.png')).as_posix() + '" -nosuffix')

def finish(error=''):
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'inspection.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global stage, stamp, pc
    try:
        assert time.monotonic() - start < 150, 'timeout'
        if stage == 0:
            level.editor_request_begin_play(); stage = 1; return
        if stage == 1:
            if not level.is_in_play_in_editor() or time.monotonic() - start < 20: return
            pc = u.GameplayStatics.get_player_controller(editor.get_game_world(), 0)
            pc.show_combat_hud(); stamp = time.monotonic(); stage = 2; return
        if time.monotonic() - stamp < 3: return
        if stage == 2:
            capture('01-hud'); stage = 3
        elif stage == 3:
            pc.toggle_character_menu(); stage = 4
        elif stage == 4:
            capture('02-equipment'); stage = 5
        elif stage == 5:
            capture('03-equipment-later'); stage = 6
        elif trials and stage < 16:
            # Instance-only controlled variations; never change or save a Blueprint.
            if stage in (6, 8, 10, 12, 14):
                for actor in u.GameplayStatics.get_all_actors_of_class(editor.get_game_world(), u.UmbraPresentationActor):
                    mesh = actor.portrait_mesh
                    if stage < 12:
                        mesh.set_relative_rotation(u.Rotator(pitch=0, yaw={6: 0, 8: 90, 10: 180}[stage], roll=0), False, True)
                    elif stage == 12:
                        mesh.set_relative_rotation(u.Rotator(pitch=0, yaw=180, roll=0), False, True)
                        mesh.set_editor_property('override_materials', [])
                    elif stage == 14:
                        cc = actor.portrait_capture
                        if 'FullBody' in actor.get_name():
                            pos, aim = u.Vector(260, 0, 94), u.Vector(0, 0, 94)
                        else:
                            pos, aim = u.Vector(90, 0, 170), u.Vector(0, 0, 164)
                        cc.set_relative_location(pos, False, True)
                        cc.set_relative_rotation(u.MathLibrary.find_look_at_rotation(pos, aim), False, True)
                stage += 1
            else:
                capture({7: '04-yaw0', 9: '05-yaw90', 11: '06-yaw180', 13: '07-yaw180-original-materials', 15: '08-framing',
                         }[stage])
                stage += 1
        else: finish(); return
        stamp = time.monotonic()
    except Exception: finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)

