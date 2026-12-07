"""Read saved surface routing and exercise real basic hits on four victim surface cases."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()).resolve() / 'SwordSurfaceAudio'
out.mkdir(parents=True, exist_ok=True)
L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows = list(library.events)
swings = [e for e in rows if e.event == u.UmbraAudioEvent.ATTACK_SWING and str(e.match.character_type) == 'Player.Greystone']
assert len(swings) == 1 and [s.get_name() for s in swings[0].sounds] == ['swordswing_fast_02']
swords = (u.UmbraWeaponType.ONE_HANDED_SWORD, u.UmbraWeaponType.TWO_HANDED_SWORD, u.UmbraWeaponType.RAPIER)
hits = [e for e in rows if e.event == u.UmbraAudioEvent.HIT and e.match.weapon in swords]
assert len(hits) == 12
for e in hits:
    material = {u.PhysicalSurface.SURFACE_TYPE_DEFAULT: 'Flesh', u.PhysicalSurface.SURFACE_TYPE1: 'Flesh',
        u.PhysicalSurface.SURFACE_TYPE2: 'Metal', u.PhysicalSurface.SURFACE_TYPE3: 'Wood'}[e.match.surface]
    assert len(e.sounds) == 5 and all('/Sword_On_' + material + '/' + material + '/' in s.get_path_name() for s in e.sounds)
cases = [('robot_default', None, 'Metal'), ('flesh', u.PhysicalSurface.SURFACE_TYPE1, 'Flesh'),
    ('wood', u.PhysicalSurface.SURFACE_TYPE3, 'Wood'), ('unspecified', u.PhysicalSurface.SURFACE_TYPE_DEFAULT, 'Flesh')]
state = dict(stage='start', cases=[])
began = time.monotonic()
world = player = target = case = None
enemy = u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
enemy_component = u.get_default_object(enemy.generated_class()).get_component_by_class(u.UmbraAudioComponent)
original_surface = enemy_component.hit_surface
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    enemy_component.set_editor_property('hit_surface', original_surface)
    state.update(result='failed' if error else 'passed', error=error)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, target, case
    try:
        assert time.monotonic() - began < 150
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
            player.player_state.get_equipment_component().unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            L.set_skill_test_attribute(player, 'CriticalChance', 0)
            u.SystemLibrary.execute_console_command(world, 'log LogUmbra Verbose')
            state['stage'] = 'next'
        now = u.GameplayStatics.get_time_seconds(world)
        if state['stage'] == 'next':
            if len(state['cases']) == len(cases):
                finish()
                return
            name, surface, material = cases[len(state['cases'])]
            if surface is not None:
                # HitSurface is defaults-only: spawn a fresh fixture from an in-memory
                # CDO change instead of editing a live instance or saving test assets.
                enemy_component.set_editor_property('hit_surface', surface)
                old_targets = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter)
                spawned = u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(target)
                assert spawned
                for old in old_targets:
                    old.destroy_actor()
            target = L.prepare_skill_test(world)
            target.set_actor_location(player.get_actor_location() + u.Vector(0, 100, 0), False, True)
            component = target.get_component_by_class(u.UmbraAudioComponent)
            if surface is None:
                assert component.hit_surface == u.PhysicalSurface.SURFACE_TYPE2, 'Robot blueprint metal surface did not persist'
            else:
                assert component.hit_surface == surface
            case = dict(name=name, material=material, surface=str(component.hit_surface), target=target.get_name(),
                start=now, attacks=0, hp_before=L.read_test_attribute(target, 'Health'))
            state['cases'].append(case)
            state['stage'] = 'run'
            return
        elapsed = now - case['start']
        if elapsed < 6.0 and int(elapsed / 1.1) >= case['attacks']:
            assert L.start_audio_test_attack(player, target)
            case['attacks'] += 1
        if elapsed > 7.5:
            case.update(end=now, hp_after=L.read_test_attribute(target, 'Health'))
            assert case['hp_after'] < case['hp_before']
            state['stage'] = 'next'
    except Exception as error:
        u.log_error(traceback.format_exc())
        finish(repr(error))

callback = u.register_slate_post_tick_callback(tick)
