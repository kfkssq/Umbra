"""PIE verification of saved growth and existing GAS recovery; no gameplay assets saved."""
import unreal as u
import time, json, traceback
from pathlib import Path

L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
out = Path(u.Paths.project_saved_dir()) / 'PlayerHealthGrowth'
out.mkdir(exist_ok=True)
report = {'checks': []}
stage = 'start'
began = stamp = time.monotonic()
player = world = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(condition, label):
    assert condition, label
    report['checks'].append(label)

def read(name):
    if name == 'HealthRegen':
        return player.player_state.get_attribute_set().get_editor_property('health_regen').get_editor_property('current_value')
    return L.read_test_attribute(player, name)

def set_value(name, value):
    assert L.set_skill_test_attribute(player, name, value), name

def advance(name):
    global stage, stamp
    stage, stamp = name, time.monotonic()

def finish(error=''):
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global player, world
    try:
        assert time.monotonic() - began < 150, stage
        if stage == 'start':
            level.editor_request_begin_play()
            advance('wait')
        elif stage == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - stamp < 8:
                return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player:
                return
            # Suppress incoming damage without changing the actor's initialized stats.
            for enemy in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter):
                enemy.set_editor_property('ai_behavior_enabled', False)
            report['initial'] = {n: read(n) for n in ['Health', 'MaxHealth', 'HealthRegen']}
            progress = player.player_state.get_progression_component()
            check(progress.character_growth.get_path_name().startswith('/Game/Balance/V1/CT_CharacterGrowth'), 'Player uses saved growth table')
            check(progress.level == 1, 'Fresh PIE level one')
            report['equipment_health'] = read('MaxHealth') - 690
            check(read('MaxHealth') >= 690, 'Level one max health includes new base')
            set_value('Health', read('MaxHealth') - 100)
            report['default_start'] = read('Health')
            report['default_time'] = u.GameplayStatics.get_time_seconds(world)
            advance('default_recovery')
        elif stage == 'default_recovery':
            if time.monotonic() - stamp < 3:
                return
            elapsed = u.GameplayStatics.get_time_seconds(world) - report['default_time']
            gained = read('Health') - report['default_start']
            report['default_recovery'] = dict(seconds=elapsed, gained=gained)
            check(abs(gained - min(100, elapsed * report['initial']['HealthRegen'])) < max(1, report['initial']['HealthRegen'] * .4), 'Default configured recovery matches elapsed time')
            set_value('HealthRegen', 10)
            set_value('Health', read('MaxHealth') - 100)
            report['probe_start'] = read('Health')
            report['probe_time'] = u.GameplayStatics.get_time_seconds(world)
            advance('probe')
        elif stage == 'probe':
            if time.monotonic() - stamp < 3:
                return
            elapsed = u.GameplayStatics.get_time_seconds(world) - report['probe_time']
            gained = read('Health') - report['probe_start']
            report['probe'] = dict(seconds=elapsed, gained=gained, rate=10)
            check(gained > 0 and abs(gained - 10 * elapsed) < 4, 'Live GAS recovery at ten HP per second')
            set_value('Health', read('MaxHealth') - 1)
            advance('cap')
        elif stage == 'cap':
            if time.monotonic() - stamp < 1:
                return
            check(abs(read('Health') - read('MaxHealth')) < .01, 'Recovery caps at max health')
            progress = player.player_state.get_progression_component()
            progress.grant_experience(progress.get_required_experience())
            check(progress.level == 2, 'Actual XP grant levels player')
            report['level_two_max'] = read('MaxHealth')
            check(abs(read('MaxHealth') - (760.56 + report['equipment_health'])) < .02, 'GAS level two health matches LoL growth plus equipment')
            set_value('Health', 0)
            advance('dead')
        elif stage == 'dead':
            if time.monotonic() - stamp < 1:
                return
            check(read('Health') == 0, 'Recovery does not revive zero-health player')
            finish()
    except Exception:
        finish(traceback.format_exc())

handle = u.register_slate_post_tick_callback(tick)
