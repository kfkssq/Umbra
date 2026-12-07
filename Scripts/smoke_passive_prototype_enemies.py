"""Verify AI-off saved samples do not pursue a nearby player; no tuning changes."""
import unreal as u
import time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyClassReview'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
samples=[a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Prototype_ARPG_')]
assert len(samples)==3
for a in samples:
    assert not a.get_editor_property('ai_behavior_enabled')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[]};phase='start';start=time.monotonic();stamp=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'passive-pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(dt):
    global phase,stamp,enemies,homes,player
    try:
        assert time.monotonic()-start<120,'timeout'
        if phase=='start':
            if time.monotonic()-start<4:return
            level.editor_request_begin_play();phase='wait';return
        world=editor.get_game_world()
        if not world:return
        player=u.GameplayStatics.get_player_character(world,0)
        if not player:return
        now=u.GameplayStatics.get_time_seconds(world)
        if phase=='wait':
            if now<5:return
            enemies=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraARPGEnemyCharacter) if a.get_actor_label().startswith('Prototype_ARPG_')]
            assert len(enemies)==3
            homes=[a.get_actor_location() for a in enemies]
            player.set_actor_location(u.Vector(0,1600,100),False,True)
            stamp=now;phase='observe';return
        if phase=='observe' and now-stamp>6:
            for a,p in zip(enemies,homes):
                assert not a.get_editor_property('ai_behavior_enabled')
                assert 'DISABLED' in str(a.get_controller().state)
                assert a.get_controller().repath_count==0
                assert (a.get_actor_location()-p).length()<2
                report['checks'].append(a.get_actor_label()+': saved AI off, disabled controller, no repath or movement near player')
            finish()
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
