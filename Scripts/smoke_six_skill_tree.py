"""Actual saved WBP, six definitions, node selection, navigation bounds and menu lifecycle."""
import unreal as u
import time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SixSkillTree';out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'stage':'start','checks':[]};start=stamp=time.monotonic()
world=pc=menu=tree=equipment=None
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0],previous[1],bool(previous[2]))
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(delta):
    global stamp,world,pc,menu,tree,equipment
    try:
        assert time.monotonic()-start<120,'Timeout '+state['stage']
        stage=state['stage']
        if stage=='start':level.editor_request_begin_play();state['stage']='prepare';return
        if stage=='prepare' and level.is_in_play_in_editor() and time.monotonic()-start>14:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            equipment=next(w for w in u.ObjectIterator(u.UmbraEquipmentMenu) if w.get_owning_player()==pc)
            menu.show_skills_page()
            tree=lib.find_presentation_widget(menu,'SkillTreeView')
            assert isinstance(tree,u.UmbraSkillTreeView)
            stamp=time.monotonic();state['stage']='overview';return
        if time.monotonic()-stamp<2:return
        if stage=='overview':
            assert not equipment.is_page_active()
            for width,height in [(1440,900),(1280,720)]:
                assert lib.render_service_screen(bp,str(out/('overview_'+str(width)+'.png')),u.Vector2D(width,height))
            shot('pie-overview');state['overview_zoom']=tree.view_zoom
            state['stage']='select';stamp=time.monotonic();return
        if stage=='select':
            for i in range(6):
                quick=lib.find_presentation_widget(tree,'SkillShortcut'+str(i));quick.activate_node()
                assert quick.get_content().slot.horizontal_alignment==u.HorizontalAlignment.H_ALIGN_FILL
                assert lib.find_presentation_widget(tree,'SkillNode_%d_0'%i).get_content().slot.vertical_alignment==u.VerticalAlignment.V_ALIGN_FILL
                assert tree.selected_skill==i and tree.selected_node_kind==0
                assert str(lib.find_presentation_widget(tree,'SelectedSkillName').get_text())==str(quick.definition.display_name)
                assert str(lib.find_presentation_widget(tree,'SelectedSkillDescription').get_text())==str(quick.definition.description)
                for k in range(1,6):
                    lib.find_presentation_widget(tree,'SkillNode_%d_%d'%(i,k)).activate_node()
                    assert tree.selected_skill==i and tree.selected_node_kind==k
                    assert '占位' in str(lib.find_presentation_widget(tree,'SelectedSkillDescription').get_text())
            tree.zoom_at(100,u.Vector2D(500,310));assert abs(tree.view_zoom-tree.max_zoom)<.001
            tree.zoom_at(.001,u.Vector2D(500,310));assert abs(tree.view_zoom-tree.min_zoom)<.001
            tree.focus_skill(2);tree.pan_canvas(u.Vector2D(100000,-100000))
            assert abs(tree.view_pan.x)<4000 and abs(tree.view_pan.y)<4000
            tree.select_node(2,2);tree.focus_skill(2)
            assert not lib.find_presentation_widget(tree,'LearnSkillButton').get_is_enabled()
            state['checks']+=['All six shortcuts show actual definition name and description','All thirty placeholders selectable without granting skills','Zoom clamps and pan bounds','Learning disabled']
            stamp=time.monotonic();state['stage']='focus';return
        if stage=='focus':
            shot('pie-focus');stamp=time.monotonic();state['stage']='reset';return
        if stage=='reset':
            tree.reset_view();assert abs(tree.view_zoom-state['overview_zoom'])<.001
            menu.show_character_page();assert equipment.is_page_active()
            menu.show_skills_page();assert not equipment.is_page_active()
            assert lib.find_presentation_widget(menu,'SkillTreeView')==tree
            pc.toggle_character_menu();assert not equipment.is_page_active()
            state['checks'].append('Overview reset and original character-menu lifecycle retained')
            level.editor_request_end_play();state['stage']='end';return
        if stage=='end' and not level.is_in_play_in_editor():finish()
    except Exception as e:u.log_error('SIX_SKILL_TREE '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
