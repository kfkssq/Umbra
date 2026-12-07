"""Three original explosion assets, one capture each. No asset or map saves."""
import unreal as u
import time, json, traceback, hashlib
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
out = root / globals().get('REVIEW_OUTPUT', 'Saved/PoisonFireCandidates')
out.mkdir(parents=True, exist_ok=True)
candidates = globals().get('REVIEW_CANDIDATES', [
    ('A_ProjectileExplosion', '/Game/Asset/ProjectileHitVFX/NS/NS_HIt_Explosion'),
    ('B_BlazeBlast', '/Game/Asset/__AoeVFX/NS/NS_AOE_BlazeBlast'),
    ('C_FirePackMedium', '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Mid_002_02'),
])
systems = []
report = {'candidates': [], 'shots': [], 'error': '', 'status': 'running'}
for name, path in candidates:
    asset = u.load_asset(path)
    assert isinstance(asset, u.NiagaraSystem), path
    audit = u.UmbraSkillEditorLibrary.filter_wave_emitters(asset, [])
    (out / (name + '_audit.txt')).write_text(audit, encoding='utf-8')
    disk = root / 'Content' / (path.removeprefix('/Game/') + '.uasset')
    report['candidates'].append(dict(name=name, asset=path, source_sha256=hashlib.sha256(disk.read_bytes()).hexdigest(),
                                     audio_renderer='NiagaraAudioRendererProperties' in audit))
    systems.append(asset)

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
names = []
for path in ['/Game/Enemies/DarkKnight/BP_KnightNormal', '/Game/Enemies/Skeleton/BP_SkeletonNormal']:
    bp = u.load_asset(path); assert bp
    actor = actors.spawn_actor_from_class(bp.generated_class(), u.Vector(0, 0, 110))
    names.append(actor.get_name())
camera = actors.spawn_actor_from_class(u.CameraActor, u.Vector())
camera_name = camera.get_name()
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
began = time.monotonic()
state = {'index': -1, 'ready': False, 'shot': False, 'paused': False, 'stamp': 0.}
world = effect = None


def finish(error=''):
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    report.update(error=error, status='failed' if error else 'passed')
    (out / 'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()


def next_candidate():
    global effect
    if effect: effect.destroy_component(effect)
    state['index'] += 1
    if state['index'] == len(systems): finish(); return
    origin = u.Vector(0, 0, 70)
    if globals().get('REVIEW_ENEMY_CENTER', False):
        enemy = next(a for a in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter) if a.get_name() == names[0])
        origin = enemy.get_actor_location()
    effect = u.NiagaraFunctionLibrary.spawn_system_at_location(world, systems[state['index']],
        origin, u.Rotator(), u.Vector(1, 1, 1), False, False,
        u.NCPoolMethod.NONE, False)
    assert effect
    for parameter, value in globals().get('REVIEW_FLOAT_PARAMETERS', {}).items():
        effect.set_variable_float(parameter, value)
    effect.activate(True)
    report['candidates'][state['index']].update(origin=[origin.x, origin.y, origin.z],
        float_overrides=globals().get('REVIEW_FLOAT_PARAMETERS', {}))
    state.update(stamp=u.GameplayStatics.get_time_seconds(world), shot=False, paused=False, warmed=False)


def tick(dt):
    global world
    try:
        assert time.monotonic() - began < 180, 'timeout'
        if not state['ready']:
            if time.monotonic() - began < 10 or not level.is_in_play_in_editor(): return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            u.UmbraSkillEditorLibrary.prepare_skill_test(world)
            for enemy in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter):
                enemy.set_editor_property('ai_behavior_enabled', False)
                if enemy.get_controller(): enemy.get_controller().set_actor_tick_enabled(False)
                position = u.Vector(0, 0, 110) if enemy.get_name() == names[0] else u.Vector(210, 0, 110) if enemy.get_name() == names[1] else u.Vector(6000, 6000, 100)
                enemy.set_actor_location(position, False, True)
            player.set_actor_location(u.Vector(1000, 1000, 100), False, True)
            for pawn in u.GameplayStatics.get_all_actors_of_class(world, u.Character):
                if pawn.get_name() not in names:
                    pawn.set_actor_hidden_in_game(True)
            cam = next(a for a in u.GameplayStatics.get_all_actors_of_class(world, u.CameraActor) if a.get_name() == camera_name)
            target = u.Vector(70, 0, 90)
            cam.set_actor_location(target + u.Vector(650, -700, 350), False, True)
            cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(), target), False)
            u.GameplayStatics.get_player_controller(world, 0).set_view_target_with_blend(cam, 0)
            u.SystemLibrary.execute_console_command(world, 't.MaxFPS 30')
            state['ready'] = True
            next_candidate(); return
        elapsed = u.GameplayStatics.get_time_seconds(world) - state['stamp']
        if not state['warmed']:
            if elapsed < 20: return
            effect.activate(True)
            state.update(warmed=True, stamp=u.GameplayStatics.get_time_seconds(world))
            return
        if state['paused']:
            effect.set_paused(False); state['paused'] = False
        if elapsed >= globals().get('REVIEW_SHOT_TIME', .22) and not state['shot']:
            name = candidates[state['index']][0]
            effect.set_paused(True); state['paused'] = True
            u.SystemLibrary.execute_console_command(world, 'HighResShot 1280x720 filename="' + (out / (name + '.png')).as_posix() + '"')
            report['shots'].append(dict(name=name, simulation_time=elapsed))
            state['shot'] = True
        if elapsed >= 8:
            report['candidates'][state['index']]['active_at_8_seconds'] = effect.is_active()
            next_candidate()
    except Exception:
        finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
