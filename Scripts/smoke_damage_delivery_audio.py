"""Real Enhanced Input/PIE hits: delivery phases across metal, flesh and wood. No saves."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

rock_only = '-RockAudioSmoke' in u.SystemLibrary.get_command_line()
out = Path(u.Paths.project_saved_dir()).resolve() / ('RockCrackAudio' if rock_only else 'DamageAudio')
out.mkdir(exist_ok=True)
L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
enemy = u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
cdo = u.get_default_object(enemy.generated_class()).get_component_by_class(u.UmbraAudioComponent)
surface_before = cdo.hit_surface
rock = u.load_asset('/Game/Skills/Greystone/DA_LeapSlam')
cases = [(surface, kind) for surface in (2, 1, 3) for kind in ('basic', 'wave', 'storm', 'rock_center', 'rock_crack', 'rock_ring', 'lava')]
if rock_only: cases = [c for c in cases if c[1].startswith('rock_')]
state = dict(stage='start', cases=[])
began = time.monotonic()
world = player = target = aim = start = current = None
stamp = 0
old_cd = 0
u.EditorPythonScripting.set_keep_python_script_alive(True)

def now(): return u.GameplayStatics.get_time_seconds(world)
def stage(name):
    global stamp
    state['stage'] = name
    stamp = now()
def finish(error=''):
    cdo.set_editor_property('hit_surface', surface_before)
    if aim: aim.set_component_tick_enabled(True)
    if world: u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns ' + str(old_cd))
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, target, aim, start, current, old_cd
    try:
        assert time.monotonic() - began < 330, state['stage']
        if state['stage'] == 'start':
            level.editor_request_begin_play(); state['stage'] = 'wait'; return
        if state['stage'] == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - began < 8: return
            world = editor.get_game_world(); player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            start = player.get_actor_location()
            aim = u.GameplayStatics.get_player_controller(world, 0).get_component_by_class(u.UmbraSkillTargetingComponent)
            old_cd = u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns 1')
            u.SystemLibrary.execute_console_command(world, 'log LogUmbra Verbose')
            player.player_state.get_equipment_component().unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            target = L.prepare_skill_test(world)
            stage('next'); return
        if state['stage'] == 'next':
            if not cases: finish(); return
            surface, kind = cases.pop(0)
            L.interrupt_skill_test(player, False)
            aim.cancel_targeting(); aim.set_component_tick_enabled(False)
            if aim.is_wave_attack_mode(): L.inject_skill_test_input(player, 0)
            for cls in (u.UmbraRecoveryLava, u.UmbraOrbitSword):
                for actor in u.GameplayStatics.get_all_actors_of_class(world, cls): actor.destroy_actor()
            cdo.set_editor_property('hit_surface', {1:u.PhysicalSurface.SURFACE_TYPE1,2:u.PhysicalSurface.SURFACE_TYPE2,3:u.PhysicalSurface.SURFACE_TYPE3}[surface])
            old = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter)
            spawned = u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(target); assert spawned
            for actor in old: actor.destroy_actor()
            player.set_actor_location(start, False, True)
            target = L.prepare_skill_test(world)
            target.get_component_by_class(u.CapsuleComponent).set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_IGNORE)
            L.set_skill_test_attribute(player, 'CriticalChance', 0)
            target.set_actor_location(start + u.Vector(0, 180, 0), False, True)
            current = dict(surface=surface, kind=kind, target=target.get_name(), start=now(), hp_before=L.read_test_attribute(target, 'Health'))
            state['cases'].append(current)
            if kind == 'basic':
                assert L.start_audio_test_attack(player, target); stage('run')
            elif kind == 'wave':
                assert L.inject_skill_test_input(player, 0); stage('wave_toggle')
            else:
                assert L.inject_skill_test_input(player, 1 if kind == 'storm' else 4 if kind == 'lava' else 2)
                stage('run' if kind == 'storm' else 'aim')
            return
        elapsed = now() - stamp
        kind = current['kind']
        if state['stage'] == 'wave_toggle' and elapsed > .3:
            assert aim.is_wave_attack_mode()
            target.set_actor_location(start + u.Vector(900, 0, 0), False, True)
            assert L.start_audio_test_attack(player, target); stage('run'); return
        if state['stage'] == 'aim':
            if elapsed < (1.3 if kind == 'lava' else .25) or not aim.is_targeting():
                assert elapsed < 6, 'targeting missing'; return
            if not aim.update_target_location(start + u.Vector(350 if kind.startswith('rock') else 0, 0, -player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())):
                assert elapsed < 6, 'Invalid target: ' + str(aim.target_status)
                return
            ground = aim.aim_location
            if kind.startswith('rock'):
                center = ground + u.Vector(rock.leap_contact_offset.x, rock.leap_contact_offset.y, 0)
                offset = u.Vector(0, 0, 0) if kind == 'rock_center' else u.Vector(0, -290 * rock.effect_scale.x, 0) if kind == 'rock_crack' else u.Vector(rock.radius - 15, 0, 0)
                target.set_actor_location(center + offset + u.Vector(0, 0, start.z-ground.z), False, True)
            aim.confirm_targeting(); stage('run'); return
        if state['stage'] == 'run':
            if kind == 'storm': L.inject_skill_test_input(player, 1, elapsed < 2.5)
            duration = 9.5 if kind == 'lava' else 4.0
            if elapsed < duration: return
            current.update(end=now(), hp_after=L.read_test_attribute(target, 'Health'))
            assert current['hp_after'] < current['hp_before'], 'No damage: ' + kind
            (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
            stage('next')
    except Exception:
        u.log_error(traceback.format_exc()); finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)
