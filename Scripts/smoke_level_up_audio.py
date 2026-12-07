"""PIE progression transitions; dispatch counts are also verified from Output Log."""
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve()/'LevelUpAudio'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
state = {'stage': 0}
started = time.monotonic()
stamp = started
p = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out/'pie.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global p, stamp
    try:
        assert time.monotonic()-started < 90, state
        if state['stage'] == 0:
            level.editor_request_begin_play(); state['stage']=1; return
        if state['stage'] == 1:
            if time.monotonic()-started < 12 or not level.is_in_play_in_editor(): return
            world=editor.get_game_world()
            player=u.GameplayStatics.get_player_character(world,0)
            if not player: return
            p=player.player_state.get_progression_component()
            assert p.level==1
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            assert not p.grant_experience(-1)
            assert p.grant_experience(99) and p.level==1
            assert p.grant_experience(1) and p.level==2
            state['exact_level']=p.level
            stamp=time.monotonic(); state['stage']=2; return
        if state['stage'] == 2:
            if time.monotonic()-stamp < 7: return
            assert p.grant_experience(400) and p.level==4 and p.experience==50
            state['multi_level']=p.level
            stamp=time.monotonic(); state['stage']=3; return
        if state['stage'] == 3:
            if time.monotonic()-stamp < 7: return
            assert p.grant_experience(1) and p.level==4
            state['expected_feedback_events']=2
            finish()
    except Exception: finish(traceback.format_exc())

handle=u.register_slate_post_tick_callback(tick)
