"""Render and instantiate merchant dialogue in PIE without modifying map or gameplay."""
import unreal as u
import time
import json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve() / 'MerchantDialogue'
out.mkdir(parents=True, exist_ok=True)
bp = u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
assert bp
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start = stamp = time.monotonic()
state = {'stage':'start'}
view = world = None

def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0],previous[1],bool(previous[2]))
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(delta):
    global stamp, view, world
    try:
        assert time.monotonic()-start < 90, 'PIE timeout'
        if state['stage']=='start':
            level.editor_request_begin_play();state['stage']='prepare';return
        if state['stage']=='prepare' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            for width,height in [(1440,900),(1280,720)]:
                assert lib.render_service_screen(bp,str(out/('dialogue_'+str(width)+'.png')),u.Vector2D(width,height))
            world=editor.get_game_world()
            pc=u.GameplayStatics.get_player_controller(world,0)
            view=lib.show_service_screen(pc,bp)
            assert view
            for name in ['TradeResponseButton','RumourResponseButton','UpgradeResponseButton','LeaveResponseButton']:
                assert isinstance(lib.find_presentation_widget(view,name),u.Button)
            assert isinstance(lib.find_presentation_widget(view,'DialogueBodyScroll'),u.ScrollBox)
            stamp=time.monotonic();state['stage']='show';return
        if state['stage']=='show' and time.monotonic()-stamp>3:
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'pie-dialogue.png').as_posix()+'" -nosuffix')
            stamp=time.monotonic();state['stage']='shot';return
        if state['stage']=='shot' and time.monotonic()-stamp>2:
            view.remove_from_parent();level.editor_request_end_play();state['stage']='end';return
        if state['stage']=='end' and not level.is_in_play_in_editor():finish()
    except Exception as e:
        u.log_error('MERCHANT_DIALOGUE: '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
