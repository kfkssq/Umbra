"""Rendered PIE check of approved BP defaults, GAS tag-driven VFX/UI and cleanup."""
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'PoisonStatus/AccumulationFix'
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
tags = u.GameplayTagContainer()
tags.import_text('(GameplayTags=((TagName="State.Poisoned")))')
system = u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison')
render_audit = lib.filter_wave_emitters(system, [])
(out / 'render-audit.txt').write_text(render_audit, encoding='utf-8')
assert 'WorldGridMaterial' not in render_audit, 'Missing volume material: would render simulation bounds as an opaque cube'
dependencies = u.AssetRegistryHelpers.get_asset_registry().get_dependencies('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison', u.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True))
assert not any(str(path).startswith('/Game/BuffLoop/') for path in dependencies), 'Asset still depends on temporary original package'
camera = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor, u.Vector(0, 0, 0))
camera_name = camera.get_name()
began = stamp = time.monotonic()
state = {'stage': 'wait', 'checks': [], 'early_frames': []}
world = enemy = player = panel = None
u.EditorPythonScripting.set_keep_python_script_alive(True)
level.editor_request_begin_play()

def check(value, name):
    assert value, name
    state['checks'].append(name)

def fx():
    return [component for component in enemy.get_components_by_class(u.NiagaraComponent) if component.get_asset() == system]

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf-8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, enemy, player, panel, stamp
    try:
        now = time.monotonic()
        assert now - began < 150, 'Timeout'
        if state['stage'] == 'wait':
            if now - began < 10 or not level.is_in_play_in_editor(): return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            enemy = lib.prepare_skill_test(world)
            check(bool(enemy), 'Production enemy available')
            enemy.get_controller().set_actor_tick_enabled(False)
            settings = enemy.get_editor_property('statuses')
            check(settings.get_editor_property('poisoned_effect') == system, 'Saved poison reference loaded')
            check(not settings.get_editor_property('frozen_effect') and not settings.get_editor_property('burning_effect'), 'Other VFX remain unbound')
            check(abs(settings.get_editor_property('effect_offset').z + enemy.get_editor_property('capsule_component').get_unscaled_capsule_half_height()) < 0.1, 'Poison origin aligned to feet')
            camera = next(actor for actor in u.GameplayStatics.get_all_actors_of_class(world, u.CameraActor) if actor.get_name() == camera_name)
            target = enemy.get_actor_location()
            location = target + u.Vector(430, -450, 200)
            camera.set_actor_location(location, False, False)
            camera.set_actor_rotation(u.MathLibrary.find_look_at_rotation(location, target), False)
            u.GameplayStatics.get_player_controller(world, 0).set_view_target_with_blend(camera, 0)
            check(len(fx()) == 0, 'No VFX without status')
            u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy, tags)
            check(len(fx()) == 1, 'Poison tag spawns one system')
            state['component'] = fx()[0].get_name()
            stamp = now; state['stage'] = 'active'; return
        lib.inject_lab_ground_click(player, enemy.get_actor_location(), False)
        if state['stage'] == 'active':
            assert len(fx()) == 1 and fx()[0].get_name() == state['component'], 'Single persistent component'
            if now - stamp > 10 and not state.get('refreshed'):
                u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy, tags)
                u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy, tags)
                check(len(fx()) == 1 and fx()[0].get_name() == state['component'], 'Nonzero tag count changes reuse component')
                state['refreshed'] = True
            for elapsed in [1.7, 5.0, 10.0, 20.0, 30.0]:
                if now - stamp >= elapsed and elapsed not in state['early_frames']:
                    state['early_frames'].append(elapsed)
                    u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / ('poison_' + str(elapsed) + '.png')).as_posix() + '" -nosuffix')
                    return
        if state['stage'] == 'active' and now - stamp > 40:
            check(len(fx()) == 1 and fx()[0].is_active(), 'Poison VFX still active after forty seconds')
            panel = u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraEnemyTargetPanel, False)[0]
            check(lib.find_presentation_widget(panel, 'W_Buff_1').get_visibility() != u.SlateVisibility.COLLAPSED, 'Poison UI slot visible')
            u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / 'poison_active.png').as_posix() + '" -nosuffix')
            state['stage'] = 'remove'; stamp = now; return
        if state['stage'] == 'remove' and now - stamp > 1:
            u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy, tags)
            check(len(fx()) == 0, 'Status removal destroys VFX')
            check(lib.find_presentation_widget(panel, 'W_Buff_1').get_visibility() == u.SlateVisibility.COLLAPSED, 'Status removal hides icon')
            state['stage'] = 'done'; stamp = now; return
        if state['stage'] == 'done' and now - stamp > 1:
            u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / 'poison_cleared.png').as_posix() + '" -nosuffix')
            state['stage'] = 'exit'; stamp = now; return
        if state['stage'] == 'exit' and now - stamp > 1: finish()
    except Exception:
        finish(traceback.format_exc())

handle = u.register_slate_post_tick_callback(tick)


