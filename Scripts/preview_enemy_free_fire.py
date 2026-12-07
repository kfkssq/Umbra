"""Disposable live knight burning review. No captures, asset saves or CDO changes."""
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()) / 'EnemyFreeFireReview'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
L = u.UmbraSkillEditorLibrary
assert not level.is_in_play_in_editor()
system = u.load_asset(globals().get('REVIEW_SYSTEM', '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/Fire/Loop/NS_Sub_FireSmall_Loop_001'))
assert system
assert level.load_level('/Game/Maps/L_Prototype')
camera = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor, u.Vector())
camera.set_actor_label('TemporaryEnemyFireReviewCamera')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(), 't.MaxFPS 30')
began = time.monotonic()
state = 'start'
flames = []
last_refresh = 0
stills = bool(globals().get('REVIEW_FOUR_STILLS', False))
single_still = bool(globals().get('REVIEW_SINGLE_STILL', False))
full_body = bool(globals().get('REVIEW_FULL_BODY', False))
tuned_body = bool(globals().get('REVIEW_TUNED_BODY', False))
original_with_feet = bool(globals().get('REVIEW_ORIGINAL_WITH_FEET', False))
variant_names = ['NS_Sub_FireSmall_Loop_001', 'NS_Sub_FireMid_Loop_001',
                 'NS_Sub_FireLarge_Loop_004', 'NS_Sub_FireTorch_Loop_002']
variant_labels = ['Small', 'Mid', 'Large', 'Torch']
variant_index = 0
variant_started = 0
shot_taken = False
still_report = []

def change_variant(index):
    global system, variant_started, shot_taken
    system = u.load_asset('/Game/Asset/Fire_EXP_Vol01_Free/Niagara/Fire/Loop/' + variant_names[index])
    assert system
    for effect in flames:
        effect.deactivate()
        effect.set_asset(system)
        effect.activate(True)
    variant_started = time.monotonic()
    shot_taken = False

def close_after_review(dt):
    if level.is_in_play_in_editor() or time.monotonic() - closed_at < 3:
        return
    u.unregister_slate_post_tick_callback(close_callback)
    u.SystemLibrary.quit_editor()

def cleanup(error=''):
    global state
    state = 'ended'
    u.unregister_slate_post_tick_callback(callback)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    # Remove only the temporary camera created in the editor world.
    u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(camera)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    if error:
        u.log_error(error)
        (out / 'error.txt').write_text(error, encoding='utf-8')
        if level.is_in_play_in_editor():
            level.editor_request_end_play()

def tick(dt):
    global state, world, target, player, last_refresh, variant_started
    global shot_taken, variant_index, closed_at, close_callback
    try:
        if state == 'start':
            level.editor_request_begin_play()
            state = 'wait'
            return
        if state == 'wait':
            assert time.monotonic() - began < 90, 'PIE startup timeout'
            if not level.is_in_play_in_editor() or time.monotonic() - began < 8:
                return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player:
                return
            enemies = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter)
            target = next(a for a in enemies if a.get_actor_label() == 'Formation_KnightNormal_R3C2')
            for enemy in enemies:
                enemy.set_editor_property('ai_behavior_enabled', False)
                if enemy != target:
                    enemy.set_actor_hidden_in_game(True)
                    enemy.set_actor_enable_collision(False)
                    enemy.set_actor_tick_enabled(False)
            target.set_actor_location(u.Vector(0, 0, 100), False, True)
            for name, value in [('MaxHealth', 10000.), ('Health', 10000.), ('Toughness', 0.),
                                ('Shield', 0.), ('DodgeChance', 0.), ('BlockChance', 0.)]:
                L.set_skill_test_attribute(target, name, value)
            player.set_actor_hidden_in_game(True)
            player.set_actor_location(u.Vector(900, 0, 100), False, True)
            view = next(a for a in u.GameplayStatics.get_all_actors_of_class(world, u.CameraActor)
                        if a.get_actor_label() == 'TemporaryEnemyFireReviewCamera')
            focus = target.get_actor_location() + u.Vector(0, 0, 10)
            view.set_actor_location(focus + u.Vector(280, -360, 160), False, True)
            view.set_actor_rotation(u.MathLibrary.find_look_at_rotation(view.get_actor_location(), focus), False)
            u.GameplayStatics.get_player_controller(world, 0).set_view_target_with_blend(view, 0.)
            bones = {str(target.mesh.get_bone_name(i)).lower(): str(target.mesh.get_bone_name(i))
                     for i in range(target.mesh.get_num_bones())}
            # Review-only composition, deliberately separate from enemy defaults.
            placements = [('spine_02', .55), ('upperarm_l', .35), ('upperarm_r', .35)]
            if original_with_feet:
                placements += [('foot_l', 1.), ('foot_r', 1.)]
            if full_body:
                placements = [('spine_01', .22), ('spine_03', .18),
                              ('upperarm_l', .12), ('upperarm_r', .12),
                              ('lowerarm_l', .09), ('lowerarm_r', .09),
                              ('thigh_l', .12), ('thigh_r', .12),
                              ('calf_l', .09), ('calf_r', .09)]
            for name, scale in placements:
                assert name in bones, name
                selected_system = system
                if original_with_feet and name.startswith('foot_'):
                    # Keep the accepted original upper body intact. Reuse the
                    # same-source smaller, unlit copy only at the two feet.
                    selected_system = u.load_asset('/Game/Combat/Elements/NS_PerfectFire_Feet_Preview')
                    assert selected_system
                if tuned_body:
                    suffix = 'Torso' if name.startswith('spine') else 'Limb'
                    selected_system = u.load_asset('/Game/Combat/Elements/NS_PerfectFire_' + suffix + '_Preview')
                    assert selected_system
                    scale = 1.0  # Size now comes from authored Niagara parameters.
                effect = u.NiagaraFunctionLibrary.spawn_system_attached(
                    selected_system, target.mesh, bones[name], u.Vector(), u.Rotator(),
                    u.AttachLocation.KEEP_RELATIVE_OFFSET, False)
                assert effect
                effect.set_absolute(False, True, False)
                effect.set_world_rotation(u.Rotator(), False, True)
                effect.set_relative_scale3d(u.Vector(scale, scale, scale))
                if original_with_feet and name.startswith('foot_'):
                    # Raise above the boot/ground intersection so the smaller
                    # local-space fire stays readable around the ankle.
                    foot_position = target.mesh.get_socket_location(bones[name])
                    outside = view.get_actor_location() - foot_position
                    outside.z = 0
                    if outside.length() > 0:
                        outside = outside / outside.length()
                    effect.set_world_location(foot_position + outside * 9. + u.Vector(0, 0, 5), False, True)
                if full_body:
                    # Keep origins just outside armor instead of hidden inside bones.
                    position = target.mesh.get_socket_location(bones[name])
                    outward = view.get_actor_location() - position
                    outward.z = 0
                    if outward.length() > 0:
                        outward = outward / outward.length()
                    if name == 'spine_03':
                        outward = outward * -1
                    effect.set_world_location(position + outward * 7., False, True)
                flames.append(effect)
            assert L.apply_elemental_status_test_hit(player, target, 1., 3)
            last_refresh = time.monotonic()
            state = 'review'
            variant_started = time.monotonic()
            (out / 'ready.json').write_text(json.dumps({
                'result': 'ready', 'enemy': target.get_class().get_path_name(),
                'system': system.get_path_name(), 'placements': [(n, 1.0 if tuned_body else s) for n, s in placements],
                'active_components': sum(c.is_active() for c in flames),
                'fps_cap': 30, 'capture': 'single still' if single_still else ('four stills' if stills else False), 'saved_assets': False,
                'note': 'Temporary visual composition; not final status-lifecycle binding.'
            }, indent=2), encoding='utf-8')
            u.log('ENEMY_FREE_FIRE_REVIEW_READY: live knight, temporary flames=' + str(len(flames)) + '; still mode=' + str(single_still or stills))
            return
        if state == 'review':
            if not level.is_in_play_in_editor():
                cleanup()
                return
            if single_still:
                elapsed = time.monotonic() - variant_started
                if elapsed >= 8 and not shot_taken:
                    filename = 'PerfectFireKnightTuned.png' if tuned_body else ('PerfectFireKnightFullBody.png' if full_body else 'PerfectFireKnight.png')
                    if original_with_feet:
                        filename = 'PerfectFireKnightFeetEnhanced.png'
                    path = out.resolve() / filename
                    u.SystemLibrary.execute_console_command(world, 'HighResShot 1280x720 filename="' + path.as_posix() + '"')
                    shot_taken = True
                if elapsed >= 12 and shot_taken:
                    level.editor_request_end_play()
                    cleanup()
                    closed_at = time.monotonic()
                    close_callback = u.register_slate_post_tick_callback(close_after_review)
                    return
            if stills:
                elapsed = time.monotonic() - variant_started
                if elapsed >= 8 and not shot_taken:
                    # Exactly one still per variant, separated by warm-up time.
                    path = out.resolve() / ('%d-%s.png' % (variant_index + 1, variant_labels[variant_index]))
                    u.SystemLibrary.execute_console_command(world, 'HighResShot 1280x720 filename="' + path.as_posix() + '"')
                    shot_taken = True
                    still_report.append({'variant': variant_labels[variant_index], 'path': str(path),
                                         'system': system.get_path_name(), 'active': sum(c.is_active() for c in flames)})
                if elapsed >= 12 and shot_taken:
                    variant_index += 1
                    if variant_index == 4:
                        (out / 'four_stills.json').write_text(json.dumps(still_report, indent=2), encoding='utf-8')
                        level.editor_request_end_play()
                        cleanup()
                        closed_at = time.monotonic()
                        close_callback = u.register_slate_post_tick_callback(close_after_review)
                        return
                    change_variant(variant_index)
            # Keep the real Burning icon available for manual review; no per-frame
            # location updates or screenshots. Bone attachment follows animation.
            if time.monotonic() - last_refresh >= 2:
                L.set_skill_test_attribute(target, 'Health', 10000.)
                L.apply_elemental_status_test_hit(player, target, 1., 3)
                last_refresh = time.monotonic()
    except Exception:
        cleanup(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
callback = u.register_slate_post_tick_callback(tick)
