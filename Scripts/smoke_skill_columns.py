"""PIE: saved parchment layout, exclusive pages, preview actions, navigation and menu lifecycle."""
import unreal as u
import time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillColumns';out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary;bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'stage':'start','checks':[]};start=stamp=time.monotonic()
world=pc=menu=tree=equipment=None
def find(name):return lib.find_presentation_widget(tree,name)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0],previous[1],bool(previous[2]))
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(delta):
    global stamp,world,pc,menu,tree,equipment
    try:
        assert time.monotonic()-start<120,'Timeout '+state['stage']
        stage=state['stage']
        if stage=='start':level.editor_request_begin_play();state['stage']='prepare';return
        if stage=='prepare' and level.is_in_play_in_editor() and time.monotonic()-start>14:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            equipment=next(w for w in u.ObjectIterator(u.UmbraEquipmentMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView')
            assert isinstance(tree,u.UmbraSkillTreeView)
            stamp=time.monotonic();state['stage']='initial';return
        if time.monotonic()-stamp<2:return
        if stage=='initial':
            assert not equipment.is_page_active()
            assert find('SkillPageSwitcher').get_active_widget_index()==0
            assert find('ThreeColumnSkillLayout')
            assert find('TreeViewport').get_parent()==find('MiddleColumn')
            assert find('SkillDescriptionScroll').get_parent()==find('RightColumn')
            assert find('SkillTabs').get_parent()==find('MiddleColumn')
            for size in [(1280,720),(1920,1080),(1000,1000)]:
                tree.fit_layout(u.Vector2D(*size))
                scale=find('ScreenCanvas').render_transform.scale
                assert abs(scale.x-scale.y)<.0001, 'Text must scale uniformly'
                widths=[find(name).slot.get_size().x for name in ['LeftColumn','MiddleColumn','RightColumn']]
                assert abs(sum(widths)*scale.x-size[0])<.1, 'Columns must fill the background width'
            for i in range(6):
                assert not find('ShortcutLabel'+str(i))
                assert 'fg4_slotYellow' in find('SkillShortcut'+str(i)).widget_style.normal.resource_object.get_path_name()
                assert 'fg4_slotTooltip1' in find('ShortcutLevel'+str(i)+'Frame').brush.resource_object.get_path_name()
            for width,height in [(1695,900),(1280,720)]:
                assert lib.render_service_screen(bp,str(out/('page_'+str(width)+'.png')),u.Vector2D(width,height))
            shot('pie-page-1');state['fit_zoom']=tree.view_zoom
            state['stage']='select';stamp=time.monotonic();return
        if stage=='select':
            for i in range(6):
                quick=find('SkillShortcut'+str(i));quick.on_clicked.broadcast()
                assert tree.selected_skill==i and tree.selected_node_kind==0
                assert find('SkillPageSwitcher').get_active_widget()==find('SkillPage'+str(i))
                assert not find('SelectedSkillName')
                assert str(find('SelectedSkillDescription').get_text())==str(quick.definition.description)
                assert '升级技能' in str(find('UpgradeActionLabel').get_text())
                for k in range(1,6):
                    find('SkillNode_%d_%d'%(i,k)).on_clicked.broadcast()
                    assert tree.selected_skill==i and tree.selected_node_kind==k
                    assert find('SkillPageSwitcher').get_active_widget_index()==i
                    assert '待配置' in str(find('SelectedSkillDescription').get_text())
                    assert '解锁节点' in str(find('UpgradeActionLabel').get_text())
            tree.zoom_at(100,u.Vector2D(500,250));assert abs(tree.view_zoom-tree.max_zoom)<.001
            tree.zoom_at(.001,u.Vector2D(500,250));assert abs(tree.view_zoom-tree.min_zoom)<.001
            tree.focus_skill(2);tree.pan_canvas(u.Vector2D(100000,-100000));assert abs(tree.view_pan.x)<4000 and abs(tree.view_pan.y)<4000
            tree.focus_skill(2);tree.select_node(2,2)
            assert not find('LearnSkillButton').get_is_enabled()
            assert not find('SelectedSkillLevel')
            state['checks']+=['Parchment limited to branch region; common background fills menu','Six tabs select six exclusive pages and real skill descriptions','All 30 placeholders keep current page and show unlock preview','Zoom/pan bounds and per-page reset','Upgrade disabled and no invented levels or costs']
            state['stage']='branch';stamp=time.monotonic();return
        if stage=='branch':
            shot('pie-page-3-branch');tree.reset_view();assert abs(tree.view_zoom-state['fit_zoom'])<.001
            assert find('SkillPageSwitcher').get_active_widget_index()==2
            state['stage']='return';stamp=time.monotonic();return
        if stage=='return':
            menu.show_character_page();assert equipment.is_page_active()
            menu.show_skills_page();assert not equipment.is_page_active()
            assert lib.find_presentation_widget(menu,'SkillTreeView')==tree
            assert find('SkillPageSwitcher').get_active_widget_index()==2
            pc.toggle_character_menu();assert not equipment.is_page_active()
            state['checks'].append('Character-menu lifecycle and selected page retained')
            level.editor_request_end_play();state['stage']='end';return
        if stage=='end' and not level.is_in_play_in_editor():finish()
    except Exception as e:u.log_error('SKILL_PAGES '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
