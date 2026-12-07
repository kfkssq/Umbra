"""Rendered PIE: level up, inspect attached effect, capture and check cleanup."""
import unreal as u
from pathlib import Path
import json,time,traceback
out=Path(u.Paths.project_saved_dir()).resolve()/'LevelUpVFX';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();stamp=start;state={'stage':0};player=p=world=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def effects():
    return [c for c in player.get_components_by_class(u.NiagaraComponent) if c.get_asset() and 'NS_Level_Up_FULL_Custom' in c.get_asset().get_name()]
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global stamp,world,player,p
    try:
        assert time.monotonic()-start<120,state
        if state['stage']==0:
            level.editor_request_begin_play();state['stage']=1;return
        if state['stage']==1:
            if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            p=player.player_state.get_progression_component()
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            assert not effects()
            assert p.grant_experience(100)
            state['spawn_count']=len(effects());assert state['spawn_count']==1
            stamp=time.monotonic();state['stage']=2;return
        if state['stage']==2:
            if time.monotonic()-stamp<.6:return
            fx=effects();assert fx
            state['effect']=fx[0].get_asset().get_path_name()
            state['scale']=str(fx[0].get_world_scale())
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            state['stage']=3;return
        if state['stage']==3:
            if time.monotonic()-stamp<7:return
            assert not effects(),'Effect did not clean up'
            assert p.grant_experience(400) and p.level==4
            assert len(effects())==1,'Cross-level grant duplicated effect'
            stamp=time.monotonic();state['stage']=4;return
        if state['stage']==4:
            if time.monotonic()-stamp<.3:return
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            state['stage']=5;return
        if state['stage']==5:
            if time.monotonic()-stamp<7:return
            assert not effects()
            assert p.grant_experience(1) and not effects()
            finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
