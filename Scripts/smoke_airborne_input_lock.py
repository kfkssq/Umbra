"""PIE regression: committed slot 3/5 survive movement and competing skill input. No saves."""
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'AirborneInputLock'
out.mkdir(exist_ok=True)
lib = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
state = dict(stage='start', checks=[], cases=[])
cases = [(2, 'movement'), (4, 'movement'), (4, 'cancel_aim'), (2, 'forced_cancel')]
began = time.monotonic()
world = player = aim = None
stamp = 0
cooldowns = 0
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(ok, label):
    assert ok, label
    state['checks'].append(label)

def now(): return u.GameplayStatics.get_time_seconds(world)
def stage(name):
    global stamp
    state['stage'] = name
    stamp = now()

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    if aim: aim.set_component_tick_enabled(True)
    if world: u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns '+str(cooldowns))
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out/'pie.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, aim, start, ground, definition, case, cooldowns
    try:
        assert time.monotonic()-began < 180, 'timeout '+state['stage']
        if state['stage'] == 'start':
            level.editor_request_begin_play(); state['stage'] = 'wait'; return
        if state['stage'] == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic()-began < 8: return
            world = editor.get_game_world(); player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            aim = u.GameplayStatics.get_player_controller(world, 0).get_component_by_class(u.UmbraSkillTargetingComponent)
            start = player.get_actor_location()
            cooldowns = u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns 1')
            stage('next'); return
        if state['stage'] == 'next':
            if not cases: finish(); return
            slot, mode = cases.pop(0)
            case = dict(slot=slot+1, mode=mode, apex=0, impact=False, injected=0)
            state['cases'].append(case)
            lib.prepare_skill_test(world)
            player.set_actor_location(start, False, True)
            definition = u.load_asset('/Game/Skills/Greystone/DA_'+('LeapSlam' if slot == 2 else 'StoneRecovery'))
            ground = start + u.Vector(300, 0, -player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
            aim.set_component_tick_enabled(False)
            check(lib.inject_skill_test_input(player, slot), 'slot input '+str(slot+1))
            stage('activate'); return
        elapsed = now()-stamp
        if state['stage'] == 'activate':
            if elapsed < .15: return
            if case['slot'] == 3:
                check(aim.is_targeting(), 'leap preview opens')
                check(aim.update_target_location(ground), 'leap target valid')
                aim.confirm_targeting()
            stage('flight'); return
        if state['stage'] == 'flight':
            height = player.get_actor_location().z-start.z
            case['apex'] = max(case['apex'], height)
            impacts = u.GameplayStatics.get_all_actors_of_class(world, definition.strike_visual_class)
            if impacts: case['impact'] = True
            if case['mode'] == 'forced_cancel' and height > 70 and not case.get('cancelled'):
                lib.interrupt_skill_test(player, False); case['cancelled'] = True
            elif not case['impact'] and case['mode'] != 'forced_cancel':
                check(lib.inject_movement_test_input(player, u.Vector2D(1, 0)), 'movement injection')
                lib.interrupt_skill_test(player, True)
                case['injected'] += 1
                # Competing skill/dash inputs must not replace the airborne montage.
                for slot in (1, 3, 5, 7): lib.inject_skill_test_input(player, slot, case['injected'] % 2 == 0)
            if case['slot'] == 5 and aim.is_targeting():
                check(case['apex'] > 2000, 'recovery reaches sky despite input')
                if case['mode'] == 'cancel_aim':
                    aim.cancel_targeting(); stage('cancelled'); return
                if not case.get('confirmed'):
                    check(aim.update_target_location(ground), 'recovery target valid')
                    aim.confirm_targeting(); case['confirmed'] = True
            if elapsed < 8: return
            if case['mode'] == 'forced_cancel':
                check(case.get('cancelled') and not case['impact'], 'forced cancellation still prevents impact')
            else:
                check(case['impact'] and case['apex'] > 100, 'airborne cast lands with impact')
                check(case['injected'] > 5, 'repeated input tested')
            stage('cleanup'); return
        if state['stage'] == 'cancelled':
            if elapsed < .3: return
            check(not aim.is_targeting() and not player.mesh.get_editor_property('hidden_in_game'), 'explicit aim cancel restores player')
            check(not u.GameplayStatics.get_all_actors_of_class(world, definition.strike_visual_class), 'cancel has no impact')
            stage('cleanup'); return
        if state['stage'] == 'cleanup':
            if elapsed < 10: return
            stage('next')
    except Exception:
        finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)
