"""Verify persisted skill-five name in actual HUD tooltip and skill tree; no saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneIconsV2';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};started=time.monotonic();stamp=started
world=pc=slot=tree=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def check(ok,label):
    assert ok,label
    state['checks'].append(label)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'name-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    stage('cleanup')
def tick(dt):
    global world,pc,slot,tree
    try:
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='cleanup':
            if level.is_in_play_in_editor():return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
            u.unregister_slate_post_tick_callback(callback);return
        assert time.monotonic()-started<100,'timeout '+s
        if s=='start':level.editor_request_begin_play();stage('wait');return
        if s=='wait':
            if not level.is_in_play_in_editor() or elapsed<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            slots={w.slot_index:w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False)}
            slot=slots[4];check(str(slot.read_view_state().name)=='凤凰俯冲','HUD slot five reads persisted new name')
            check(str(slots[5].read_view_state().name)=='战意','Slot six remains Battle Focus')
            stage('hover');return
        if s=='hover':
            anchor=lib.find_presentation_widget(slot,'ContentBorder');g=anchor.get_paint_space_geometry();size=u.SlateLibrary.get_local_size(g)
            pixel,_=u.SlateLibrary.local_to_viewport(world,g,u.Vector2D(size.x*.5,size.y*.5))
            pc.set_mouse_location(int(pixel.x),int(pixel.y));slot.refresh_skill()
            if elapsed<2:return
            tips=[w for w in u.ObjectIterator(u.UmbraSkillTooltip) if w.get_owning_player()==pc and w.is_in_viewport()]
            if not tips and elapsed<8:return
            check(bool(tips),'Actual hover tooltip visible')
            check(any(str(lib.find_presentation_widget(t,'SkillName').get_text())=='凤凰俯冲' for t in tips),'Tooltip heading is Phoenix Dive')
            shot('phoenix-tooltip');stage('open-tree');return
        if s=='open-tree' and elapsed>.5:
            pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView');tree.select_node(4,0);stage('tree');return
        if s=='tree' and elapsed>1:
            check(tree.selected_skill==4,'Skill tree selects skill five')
            check(str(lib.find_presentation_widget(tree,'SelectedSkillName').get_text())=='凤凰俯冲','Skill tree detail title updated')
            check('凤凰俯冲' in str(lib.find_presentation_widget(tree,'HeaderSkillName').get_text()),'Skill tree page header updated')
            shot('phoenix-tree');stage('done');return
        if s=='done' and elapsed>.5:finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
