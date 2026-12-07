"""Production poison: real skill refreshes, reuse, expiry and death; no screenshots."""
import unreal as u, time, json, traceback
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve()/'PoisonStatus/ProductionBinding'
out.mkdir(parents=True, exist_ok=True)
system = u.load_asset('/Game/Combat/Elements/Review/Poison/NS_PoisonCenterApproved')
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
L = u.UmbraSkillEditorLibrary
report = {'checks': [], 'samples': []}
began = time.monotonic(); stage = 'start'; index = -1

def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def fx(): return [c for c in enemy.get_components_by_class(u.NiagaraComponent) if c.get_asset()==system]
def hit(): assert L.apply_elemental_status_test_hit(player,enemy,1.,7)
def next_enemy():
    global index, enemy, stamp, last_hit, identity, stage, duration, health_at_expiry
    index += 1
    if index == len(targets): finish(); return
    enemy = targets[index]
    for name,value in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:
        L.set_skill_test_attribute(enemy,name,value)
    assert enemy.get_editor_property('statuses').get_editor_property('poisoned_effect') == system
    enemy.set_actor_location(u.Vector(0,0,110),False,True)
    hit(); assert len(fx())==1
    identity=fx()[0].get_path_name()
    assert fx()[0].get_editor_property('relative_location').length() < .01
    stamp=last_hit=u.GameplayStatics.get_time_seconds(world)
    duration=60. if index in (0,2) else 8.
    stage='refresh'

def tick(dt):
    global stage,world,player,targets,last_hit,stamp
    try:
        assert time.monotonic()-began < 240,'timeout'
        if stage=='start': level.editor_request_begin_play(); stage='wait'; return
        if stage=='wait':
            if time.monotonic()-began<10 or not level.is_in_play_in_editor(): return
            world=editor.get_game_world(); player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in enemies:e.set_editor_property('ai_behavior_enabled',False)
            targets=[next(e for e in enemies if e.get_actor_label()=='Formation_'+key+'_R3C2')
                for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']]
            next_enemy();return
        now=u.GameplayStatics.get_time_seconds(world)
        if stage=='refresh':
            assert len(fx())==1 and fx()[0].get_path_name()==identity,'component recreated/duplicated'
            if now-stamp >= duration:
                report['checks'].append(enemy.get_class().get_path_name()+': '+str(duration)+'s real skill refresh, one original component')
                stamp=now;stage='expiry';return
            if now-last_hit>=1.:
                hit();last_hit=now
                report['samples'].append({'enemy':index,'elapsed':round(now-stamp,2),'components':len(fx())})
        elif stage=='expiry':
            wait=enemy.get_editor_property('statuses').get_editor_property('poisoned_duration')+1.
            if now-stamp < wait:return
            assert not fx(),'expiry leaked'
            hit();assert len(fx())==1,'reapply missing'
            L.set_skill_test_attribute(enemy,'Health',.01);hit()
            assert not fx(),'death leaked'
            report['checks'].append('natural expiry, reapply and death cleanup passed')
            next_enemy()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
