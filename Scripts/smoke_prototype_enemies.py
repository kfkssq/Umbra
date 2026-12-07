"""Rendered PIE smoke of saved placements; command-line script runs exit on completion."""
import unreal as u
import time
import json
import traceback
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
exec(compile((root / 'Scripts/place_prototype_enemies.py').read_text(encoding='utf-8-sig'), 'place_prototype_enemies.py', 'exec'))
assert level.load_level('/Game/Maps/L_Prototype')
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
L = u.UmbraSkillEditorLibrary
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
result = {'checks': [], 'variants': []}
started = time.monotonic()
phase = 'start'
index = 0
stamp = 0
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    result.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    global phase, index, stamp, enemies, player, world, homes
    try:
        assert time.monotonic() - started < 180, 'PIE timeout: ' + phase
        if phase == 'start':
            if time.monotonic() - started < 4:
                return
            level.editor_request_begin_play()
            phase = 'wait'
            return
        world = editor.get_game_world()
        if not world:
            return
        player = u.GameplayStatics.get_player_character(world, 0)
        if not player:
            return
        now = u.GameplayStatics.get_time_seconds(world)
        if phase == 'wait':
            if now < 8:
                return
            enemies = sorted([e for e in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraARPGEnemyCharacter)
                              if e.get_actor_label().startswith('Prototype_ARPG_')], key=lambda e: e.get_actor_label())
            assert len(enemies) == 3
            homes = [e.get_actor_location() for e in enemies]
            for e in enemies:
                assert isinstance(e.get_controller(), u.UmbraARPGEnemyController)
                assert not e.get_editor_property('ai_behavior_enabled')
                assert len(e.armor_parts) == 5 and all(p.is_visible() and p.get_skeletal_mesh_asset() for p in e.armor_parts)
                assert abs(L.read_test_attribute(e, 'MaxHealth') - e.definition.attributes.max_health) < .1
                assert len(L.get_lab_navigation_path(player, e.get_actor_location())) >= 2
            result['checks'].append('Three saved passive variants: controllers, disabled AI, five visible parts, GAS health and navigable paths')
            # Isolate each sample in PIE only; saved map retains every enemy and its AI.
            for e in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter):
                e.set_editor_property('ai_behavior_enabled', False)
            L.set_skill_test_attribute(player, 'MaxHealth', 10000.)
            L.set_skill_test_attribute(player, 'Health', 10000.)
            phase = 'next'
        if phase == 'next':
            if index == len(enemies):
                finish()
                return
            e = enemies[index]
            player.set_actor_location(homes[index] + u.Vector(0, -600, 0), False, True)
            e.set_editor_property('ai_behavior_enabled', True)
            stamp = now
            phase = 'chase'
        elif phase == 'chase' and now - stamp > 5:
            e = enemies[index]
            distance = (e.get_actor_location() - homes[index]).length()
            assert e.get_controller().repath_count > 0 and distance > 150, e.get_actor_label() + ' did not pursue'
            result['variants'].append({'label': e.get_actor_label(), 'moved_cm': distance,
                                       'repaths': e.get_controller().repath_count, 'state': str(e.get_controller().state)})
            if index == 0:
                u.UmbraSurvivalTestLibrary.capture_survival_viewport(player, str(out / 'in-game.png'))
            e.set_editor_property('ai_behavior_enabled', False)
            index += 1
            phase = 'next'
    except Exception:
        finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)
