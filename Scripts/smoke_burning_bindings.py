"""Real damage -> GAS -> bound VFX lifecycle, no screenshots or asset saves."""
import unreal as u, time, json, traceback
from pathlib import Path
out = Path(u.Paths.project_saved_dir()) / 'EnemyFreeFireReview'
L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(), 't.MaxFPS 30')
assets = [u.load_asset('/Game/Asset/Vefects/Free_Fire/Shared/Particles/NS_Fire_Small_Simple'),
          u.load_asset('/Game/Combat/Elements/NS_PerfectFire_Feet_Preview')]
report = {'checks': [], 'variants': []}
state = 'start'; began = time.monotonic(); index = -1

def check(ok, text):
    assert ok, text
    report['checks'].append(text)

def fx():
    return [c for c in enemy.get_components_by_class(u.NiagaraComponent) if c.get_asset() in assets]

def hit(element=3):
    check(L.apply_elemental_status_test_hit(player, enemy, 10., element), 'settled hit ' + str(element))

def finish(error=''):
    global closing, close_cb
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'binding_smoke.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if error: u.log_error(error)
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback)
    closing = time.monotonic(); close_cb = u.register_slate_post_tick_callback(close)

def close(dt):
    if level.is_in_play_in_editor() or time.monotonic() - closing < 3: return
    u.unregister_slate_post_tick_callback(close_cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def next_enemy():
    global index, enemy, state, stamp, identities
    index += 1
    if index == len(targets): finish(); return
    enemy = targets[index]
    report['variants'].append(enemy.get_class().get_path_name())
    for name, value in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',1000.),
                        ('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:
        L.set_skill_test_attribute(enemy,name,value)
    check(not fx(), 'initially no burning components')
    hit(); check(not fx(), 'shield prevents burning')
    L.set_skill_test_attribute(enemy,'Shield',0.)
    hit(); check(len(fx()) == 5, 'five production attachments on ' + enemy.get_actor_label())
    check(set(str(c.get_attach_socket_name()) for c in fx()) == {'spine_02','upperarm_l','upperarm_r','foot_l','foot_r'}, 'expected bones')
    identities = {c.get_path_name() for c in fx()}
    stamp = u.GameplayStatics.get_time_seconds(world); state = 'active'

def tick(dt):
    global state, world, player, targets, stamp, identities
    try:
        assert time.monotonic() - began < 180, 'timeout'
        if state == 'start': level.editor_request_begin_play(); state='wait'; return
        if state == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - began < 10: return
            world=editor.get_game_world(); player=u.GameplayStatics.get_player_character(world,0)
            if not player: return
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in enemies: e.set_editor_property('ai_behavior_enabled',False)
            targets=[next(e for e in enemies if e.get_actor_label()=='Formation_'+key+'_R3C2')
                     for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']]
            next_enemy(); return
        elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
        if state == 'active' and elapsed > 1.2:
            hit(); hit(5)
            check({c.get_path_name() for c in fx()} == identities, 'refresh and freeze reuse components')
            stamp=u.GameplayStatics.get_time_seconds(world); state='refreshed'; return
        if state == 'refreshed' and elapsed > 2:
            check({c.get_path_name() for c in fx()} == identities, 'refresh extends lifetime beyond original expiry')
            state='expiry'; return
        if state == 'expiry' and elapsed > 3.4:
            check(not fx(), 'expiry clears all five components')
            hit(); check(len(fx())==5, 'reapplication creates fresh complete set')
            if index == 3:
                parts=fx(); enemy.destroy_actor()
                check(all(not u.SystemLibrary.is_valid(c) for c in parts), 'owner destruction clears components')
            else:
                hit(7); hit()
                check(len(fx())==5, 'poison-fire reaction preserves one burning set')
                L.set_skill_test_attribute(enemy,'Health',.01); hit()
                check(not fx(), 'death clears all burning components')
            next_enemy()
    except Exception: finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
callback=u.register_slate_post_tick_callback(tick)
