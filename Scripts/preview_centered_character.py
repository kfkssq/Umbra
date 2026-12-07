"""Inspect the centered identity layout in the actual character menu during PIE."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start'}
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'centered-hero.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stamp
    try:
        assert time.monotonic()-start<100
        if state['stage']=='start':level.editor_request_begin_play();state['stage']='open';return
        if state['stage']=='open' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pc.toggle_character_menu();stamp=time.monotonic();state['stage']='inspect';return
        if state['stage']=='inspect' and time.monotonic()-stamp>2:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            hero=next(w for w in u.ObjectIterator(u.UmbraHeroInfo) if w.get_owning_player()==pc)
            find=lambda n:u.UmbraSkillEditorLibrary.find_presentation_widget(hero,n)
            assert find('CharacterPortrait').slot.get_position().x==385
            assert find('CharacterNameText').slot.get_position().y>=398
            assert str(find('CharacterClassText').get_text())=='战士'
            state['level']=str(find('CharacterLevelText').get_text())
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'05-centered-character.png').as_posix()+'" -nosuffix')
            stamp=time.monotonic();state['stage']='capture';return
        if state['stage']=='capture' and time.monotonic()-stamp>1:finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
