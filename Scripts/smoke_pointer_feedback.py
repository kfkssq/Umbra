"""Production-map PIE: real Enhanced Input, hover cursor, click FX and cleanup. No asset saves."""
import unreal as u
import time
import json
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'PointerFeedback'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
state = dict(stage='start', checks=[])
began = time.monotonic()
stamp = began
player = controller = enemy = world = destination = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(value, label):
    assert value, label
    state['checks'].append(label)

def stage(name):
    global stamp
    state['stage'] = name
    stamp = u.GameplayStatics.get_time_seconds(world) if world else time.monotonic()

def shot(name):
    u.SystemLibrary.execute_console_command(world, 'Shot filename="' + (out / (name+'.png')).as_posix() + '" -nosuffix')

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out/'pie.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global player, controller, enemy, world, destination
    try:
        assert time.monotonic()-began < 100, 'timeout '+state['stage']
        elapsed = (u.GameplayStatics.get_time_seconds(world) if world else time.monotonic())-stamp
        s = state['stage']
        if s == 'start':
            level.editor_request_begin_play(); stage('wait'); return
        if s == 'wait' and level.is_in_play_in_editor() and elapsed > 6:
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            controller = u.GameplayStatics.get_player_controller(world, 0)
            controller.set_editor_property('show_attack_highlight_debug', False)
            enemy = lib.prepare_skill_test(world)
            check(enemy is not None, 'real enemy fixture')
            check(controller.get_editor_property('attack_cursor_texture') is not None, 'saved sword texture configured')
            destination = player.get_actor_location()+u.Vector(350, -180, -96)
            stage('hover'); return
        if s == 'hover':
            lib.inject_lab_ground_click(player, enemy.get_actor_location(), False)
            if elapsed < .6: return
            check(controller.current_mouse_cursor == u.MouseCursor.CROSSHAIRS, 'enemy hover selects sword')
            shot('enemy-hover'); stage('hover_capture'); return
        if s == 'hover_capture' and elapsed > .5:
            stage('ground'); return
        if s == 'ground':
            lib.inject_lab_ground_click(player, destination, False)
            if elapsed < .6: return
            check(controller.current_mouse_cursor == controller.default_mouse_cursor, 'ground restores default cursor')
            lib.inject_lab_ground_click(player, destination, True)
            stage('release'); return
        if s == 'release':
            lib.inject_lab_ground_click(player, destination, False)
            stage('effect'); return
        if s == 'effect' and elapsed > .02:
            effect = controller.get_editor_property('move_click_effect')
            check(lib.count_skill_test_niagara(player, effect) == 1, 'valid ground click spawns one active Niagara')
            shot('ground-click'); stage('cleanup'); return
        if s == 'cleanup' and elapsed > 2:
            effect = controller.get_editor_property('move_click_effect')
            check(lib.count_skill_test_niagara(player, effect) == 0, 'one-shot click effect finishes')
            check(player.get_actor_location().distance(destination+u.Vector(0,0,96)) < 170, 'click still moves character')
            controller.toggle_character_menu()
            stage('menu'); return
        if s == 'menu' and elapsed > .3:
            check(controller.current_mouse_cursor == controller.default_mouse_cursor, 'menu uses default cursor')
            controller.toggle_character_menu()
            finish()
    except Exception as e:
        finish(str(e))

callback = u.register_slate_post_tick_callback(tick)

