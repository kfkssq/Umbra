"""Audio-enabled PIE: repeated attacks with no main hand and an actual equipped sword."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()).resolve() / 'AttackSwing'
out.mkdir(parents=True, exist_ok=True)
L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
state = dict(stage='start', cases=[])
began = time.monotonic()
world = player = target = equipment = None
stamp = 0
case = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, target, equipment, stamp, case
    try:
        assert time.monotonic() - began < 180, state['stage']
        if state['stage'] == 'start':
            level.editor_request_begin_play()
            state['stage'] = 'wait'
            return
        if state['stage'] == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - began < 8:
                return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player:
                return
            equipment = player.player_state.get_equipment_component()
            u.SystemLibrary.execute_console_command(world, 'log LogUmbra Verbose')
            state['stage'] = 'next'
        now = u.GameplayStatics.get_time_seconds(world)
        if state['stage'] == 'next':
            if len(state['cases']) == 3:
                finish()
                return
            equipped = bool(state['cases'])
            if equipped:
                item = u.load_asset('/Game/Items/Weapons/DA_Item_Test' + ('Sword' if len(state['cases']) == 1 else 'Mace'))
                # The legacy Equip API accepts fixed definitions only. Remove roll recipes in memory
                # for this isolated audio test; never save this test-only change.
                item.set_editor_property('affix_roll_configs', [])
                item.set_editor_property('generation_profile', None)
                identity = u.Guid()
                identity.import_text('(A=18371,B=28462,C=39182,D=' + str(41233 + len(state['cases'])) + ')')
                result = equipment.equip(u.UmbraEquipmentSlot.MAIN_HAND, item, identity)
                assert result == u.UmbraEquipResult.SUCCESS, str(result)
            else:
                equipment.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            target = L.prepare_skill_test(world)
            target.set_actor_location(player.get_actor_location() + u.Vector(0, 100, 0), False, True)
            L.set_skill_test_attribute(player, 'CriticalChance', 0)
            L.set_skill_test_attribute(player, 'Health', 100)
            audio = player.get_component_by_class(u.UmbraAudioComponent)
            case = dict(equipped=equipped, start=now, attacks=0,
                default_weapon=str(audio.default_weapon), context=str(audio.get_context()), character=str(audio.character_type),
                items=[dict(slot=str(i.slot), weapon=str(i.definition.weapon_type)) for i in equipment.get_snapshot().items],
                hp_before=L.read_test_attribute(target, 'Health'))
            state['cases'].append(case)
            stamp = now
            state['stage'] = 'run'
            return
        elapsed = now - stamp
        if elapsed < 10 and int(elapsed / 1.1) >= case['attacks']:
            assert L.start_audio_test_attack(player, target)
            case['attacks'] += 1
        if elapsed > 12:
            case.update(end=now, hp_after=L.read_test_attribute(target, 'Health'))
            assert case['hp_after'] < case['hp_before']
            state['stage'] = 'next'
    except Exception as error:
        u.log_error(traceback.format_exc())
        finish(repr(error))

callback = u.register_slate_post_tick_callback(tick)
