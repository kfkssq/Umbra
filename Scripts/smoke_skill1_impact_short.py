"""Audio PIE: mode toggle silence, swing/release alignment and pre-release cancellation."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()).resolve() / 'Skill1ImpactShort'
out.mkdir(parents=True, exist_ok=True)
L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
d = u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
sound = u.load_asset('/Game/Asset/Audio/Asset/Attack/swordswing_fast_01')
assert d.strike_sound == sound
library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
hit_rows=[e for e in library.events if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==d.skill_id]
assert len(hit_rows)==1 and [s.get_name() for s in hit_rows[0].sounds]==['SW_SwordWave_ImpactShort']
candidates={s.get_path_name():s for e in library.events for s in e.sounds if s}
for field in ['cast_sound','cast_voice','resolve_voice','strike_sound','projectile_sound','active_sound','end_sound']:
 s=d.get_editor_property(field)
 if s:candidates[s.get_path_name()]=s
(out/'library.json').write_text(json.dumps([dict(event=str(e.event),match=str(e.match),sounds=[s.get_path_name() for s in e.sounds]) for e in library.events],indent=2))
state = dict(stage='start', cases=[])
began = time.monotonic()
world = player = target = aim = None
stamp = 0
old_cd = 0
case = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    if world:
        u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns ' + str(old_cd))
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out / 'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, target, aim, stamp, old_cd, case
    try:
        assert time.monotonic() - began < 150, state['stage']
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
            aim = u.GameplayStatics.get_player_controller(world, 0).get_component_by_class(u.UmbraSkillTargetingComponent)
            old_cd = u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns 1')
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            assert L.inject_skill_test_input(player, 0)
            stamp = u.GameplayStatics.get_time_seconds(world)
            state['stage'] = 'toggle'
            return
        now = u.GameplayStatics.get_time_seconds(world)
        playing = L.count_skill_test_sound(player, sound)
        waves = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraSkillProjectile)
        if state['stage'] == 'toggle':
            assert not playing and not waves
            if now - stamp < .5:
                return
            assert aim.is_wave_attack_mode()
            state['toggle_silent'] = True
            state['stage'] = 'next'
        if state['stage'] == 'next':
            if len(state['cases']) == 2:
                finish()
                return
            target = L.prepare_skill_test(world)
            target.set_actor_location(player.get_actor_location() + u.Vector(900, 0, 0), False, True)
            L.set_skill_test_attribute(player,'CriticalChance',1 if state['cases'] else 0)
            case = dict(cancel=False, critical=bool(state['cases']), start=now, hp_before=L.read_test_attribute(target, 'Health'), samples=[])
            state['cases'].append(case)
            assert L.start_audio_test_attack(player, target)
            stamp = now
            state['stage'] = 'run'
            return
        elapsed = now - stamp
        hp=L.read_test_attribute(target,'Health')
        if hp<case['hp_before']:case.setdefault('hit_time',elapsed)
        if elapsed-case.get('last_sample',-1)>.035:
            case['last_sample']=elapsed
            case['samples'].append(dict(time=elapsed,hp=hp,playing=[p for p,s in candidates.items() if L.count_skill_test_sound(player,s)>0]))
        if playing and 'sound_time' not in case:
            case['sound_time'] = elapsed
            case['montage_position'] = player.mesh.get_anim_instance().montage_get_position(d.montage)
            pass
        if waves:
            case.setdefault('wave_time', elapsed)
        if case['cancel'] and elapsed > .1 and not case.get('cancelled'):
            L.interrupt_skill_test(player, False)
            case['cancelled'] = True
        if elapsed < 4.0:
            return
        assert not playing, 'swing sound leaked'
        if case['cancel']:
            assert 'sound_time' not in case and 'wave_time' not in case
        else:
            assert abs(case['sound_time'] - d.get_release_delay()) < .08
            assert abs(case['sound_time'] - case['wave_time']) < .04
            assert abs(case['montage_position'] - d.strike_time) < .05
            assert L.read_test_attribute(target, 'Health') < case['hp_before']
        case['result'] = 'passed'
        state['stage'] = 'next'
    except Exception as error:
        u.log_error(traceback.format_exc())
        finish(repr(error))

callback = u.register_slate_post_tick_callback(tick)

