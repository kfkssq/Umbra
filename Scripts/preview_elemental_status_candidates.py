"""Render original status candidates on the same enemy in an unsaved PIE session; never bind assets."""
import unreal as u
import time, traceback, json
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'ElementalStatusCandidates'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
candidates = [
    ('A_VenomCurse', '/Game/Asset/BuffLoop/NS/Vfx_VenomCurse'),
    ('B_VolumetricPoison', '/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison'),
    ('C_IceAura', '/Game/Asset/SlashTrailElemental/Niagara/Aura/NS_AuraFX_Ice'),
    ('D_FireAura', '/Game/Asset/SlashTrailElemental/Niagara/Aura/NS_AuraFX_Fire'),
]
systems = [(name, u.load_asset(path)) for name, path in candidates]
assert all(asset and isinstance(asset, u.NiagaraSystem) for _, asset in systems)
(out / 'parameters.txt').write_text('\n'.join(name + '\n' + u.UmbraSkillEditorLibrary.audit_niagara_colors(asset) for name, asset in systems), encoding='utf-8')
start = time.monotonic()
state = {'index': -1, 'stamp': start, 'ready': False, 'shot': False}
world = enemy = effect = None
preview_camera = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor, u.Vector(0, 0, 0))
camera_name = preview_camera.get_name()
u.EditorPythonScripting.set_keep_python_script_alive(True)
level.editor_request_begin_play()

def finish(error=''):
    (out / 'result.json').write_text(json.dumps({'error': error, 'candidates': candidates}, indent=2))
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, enemy, effect
    try:
        now = time.monotonic()
        if now - start > 160: raise RuntimeError('Preview timeout')
        if not state['ready']:
            if now - start < 8 or not level.is_in_play_in_editor(): return
            world = editor.get_game_world()
            enemy = u.UmbraSkillEditorLibrary.prepare_skill_test(world)
            assert enemy
            if enemy.get_controller(): enemy.get_controller().set_actor_tick_enabled(False)
            pc = u.GameplayStatics.get_player_controller(world, 0)
            location = enemy.get_actor_location()
            camera_location = location + u.Vector(430, -450, 200)
            camera = next(actor for actor in u.GameplayStatics.get_all_actors_of_class(world, u.CameraActor)
                if actor.get_name() == camera_name)
            camera.set_actor_location(camera_location, False, False)
            camera.set_actor_rotation(u.MathLibrary.find_look_at_rotation(camera_location, location), False)
            pc.set_view_target_with_blend(camera, 0)
            state.update(ready=True, stamp=now - 8)
        if now - state['stamp'] >= 8:
            if effect: effect.destroy_component(effect)
            state['index'] += 1
            if state['index'] >= len(systems): finish(); return
            name, system = systems[state['index']]
            effect = u.NiagaraFunctionLibrary.spawn_system_attached(system, enemy.mesh, 'None',
                u.Vector(0, 0, 0), u.Rotator(0, 0, 0), u.AttachLocation.KEEP_RELATIVE_OFFSET, False)
            state.update(stamp=now, shot=False)
        elif now - state['stamp'] >= .7 and not state['shot']:
            name = systems[state['index']][0]
            u.SystemLibrary.execute_console_command(world, 'Shot filename="' + (out / (name + '.png')).as_posix() + '" -nosuffix')
            state['shot'] = True
    except Exception:
        finish(traceback.format_exc())

handle = u.register_slate_post_tick_callback(tick)
