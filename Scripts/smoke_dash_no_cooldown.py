"""Rendered PIE: two real dash inputs less than the original five seconds apart."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()) / 'DashCooldownPreview'
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
L = u.UmbraSkillEditorLibrary
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
started = time.monotonic()
state = {'stage': 'warm', 'checks': []}
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(value, label):
    assert value, label
    state['checks'].append(label)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global player, world, stamp, origin
    try:
        assert time.monotonic() - started < 160, 'PIE timeout'
        if state['stage'] == 'warm':
            if time.monotonic() - started < 8: return
            for path in ['/Game/Blueprints/Player/BP_UmbraPlayerState', '/Game/Characters/Rogue/BP_SparrowPlayerState']:
                bp = u.load_asset(path)
                check(u.get_default_object(bp.generated_class()).initial_skill_slots[7].definition.cooldown_seconds == 0, path + ' saved zero cooldown')
            level.editor_request_begin_play()
            state['stage'] = 'wait'
            return
        if state['stage'] == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - started < 16: return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            assert player
            for enemy in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter): enemy.destroy_actor()
            floor = L.spawn_skill_test_wall(player)
            floor.set_actor_scale3d(u.Vector(80, 80, .1))
            floor.set_actor_location(u.Vector(5000, 5000, -5), False, True)
            player.set_actor_location(u.Vector(5000, 5000, 90), False, True)
            player.set_actor_rotation(u.Rotator(0, 0, 0), False)
            stamp = u.GameplayStatics.get_time_seconds(world)
            state['stage'] = 'settle'
            return
        now = u.GameplayStatics.get_time_seconds(world)
        if state['stage'] == 'settle':
            if now-stamp < 3: return
            state['health'] = L.read_test_attribute(player, 'Health')
            state['origin'] = str(player.get_actor_location())
            state['movement'] = str(player.get_movement_component().get_editor_property('movement_mode'))
            origin = player.get_actor_location()
            check(L.inject_skill_test_input(player, 7, True), 'first real dash input')
            stamp = now
            state['stage'] = 'first'
            return
        L.inject_skill_test_input(player, 7, now-stamp < .25)
        if now-stamp < 1.2: return
        pos = player.get_actor_location()
        distance = ((pos.x-origin.x)**2 + (pos.y-origin.y)**2)**.5
        state[state['stage'] + '_distance'] = distance
        check(abs(distance-500) < 5, state['stage'] + ' dash travels 500cm')
        if state['stage'] == 'first':
            state['interval_seconds'] = now-stamp
            check(now-stamp < 5, 'second dash begins before former cooldown expires')
            origin = pos
            check(L.inject_skill_test_input(player, 7, True), 'second real dash input')
            stamp = now
            state['stage'] = 'second'
        else: finish()
    except Exception: finish(traceback.format_exc())

handle = u.register_slate_post_tick_callback(tick)
