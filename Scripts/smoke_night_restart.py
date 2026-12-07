"""Failure/restart through actual enemy attacks and BackSpace. Does not change combat attributes."""
import unreal as u,time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state='start';start=time.monotonic();world=p=d=None;stamp=0;report={'checks':[]}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def key(n):k=u.Key();k.set_editor_property('key_name',n);return k
def finish(error=''):
    report.update(status='failed' if error else 'passed',error=error,wall_seconds=time.monotonic()-start)
    (out/'restart.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global state,world,p,d,stamp
    try:
        assert time.monotonic()-start<240,'timeout '+state
        if state=='start':
            if time.monotonic()-start<5:return
            level.editor_request_begin_play();state='wait';return
        if not level.is_in_play_in_editor():return
        world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(world)
        if state=='wait':
            if t<15:return
            d=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraDungeonDemo)[0]
            assert L.inject_lab_ground_click(p,u.Vector(-300,450,0),True),'ground click press failed'
            state='shrine';return
        if state=='shrine':
            L.inject_lab_ground_click(p,u.Vector(-300,450,0),False)
            if (p.get_actor_location()-u.Vector(-300,450,90)).length()>180:return
            report['checks'].append('Actual ground-click path reached shrine with unchanged camera')
            L.inject_target_pointer(p,key('F'),True);stamp=t;state='shrine_release';return
        if state=='shrine_release':
            if t-stamp<.15:return
            L.inject_target_pointer(p,key('F'),False)
            assert 0 in d.used_interactions,'shrine did not activate'
            report['armor_buffed']=L.read_test_attribute(p,'Armor');report['shrine_time']=t
            assert not d.interact(p),'shrine allowed repeat activation'
            report['checks'].append('Used shrine rejects immediate repeat activation')
            u.AIHelperLibrary.simple_move_to_location(p.get_controller(),u.Vector(3000,0,0));state='die';return
        if state=='die':
            if L.read_test_attribute(p,'Health')>0:return
            report['checks'].append('Actual spawned enemies killed player without stat writes')
            report['armor_dead']=L.read_test_attribute(p,'Armor')
            report['death_time']=t
            assert t-report['shrine_time']<60,'shrine expired before death; cleanup not proven'
            u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/'death.png'))
            L.inject_target_pointer(p,key('BackSpace'),True);stamp=time.monotonic();state='restart';return
        if state=='restart':
            if time.monotonic()-stamp<10:return
            d=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraDungeonDemo)[0]
            assert L.read_test_attribute(p,'Health')>0,'restart failed to create live pawn'
            assert (p.get_actor_location()-u.Vector(0,0,90)).length()<250,'restart spawn not safe entrance'
            assert not d.cleared_encounters and not d.used_interactions and not d.completed,'run state not reset'
            report['checks'].append('BackSpace reload returns live player to entrance with fresh encounters/interactions')
            report['armor_restarted']=L.read_test_attribute(p,'Armor')
            report['cooldown_debug_override']=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            assert report['cooldown_debug_override']==0,'restart lost normal cooldown enforcement'
            assert abs(report['armor_buffed']-report['armor_dead']-20)<.1,'death did not remove shrine armor'
            assert abs(report['armor_dead']-report['armor_restarted'])<.1,'restart leaked shrine armor'
            report['checks'].append('Shrine removed on death and did not leak into next run')
            finish()
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)





