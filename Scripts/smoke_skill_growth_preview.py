"""M2 layout/selection integration using the real character menu and equipment resolver."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillGrowthPreview';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};began=stamp=time.monotonic()
world=pc=player=menu=tree=banner=equipment=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def find(n):return L.find_presentation_widget(tree,n)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,player,menu,tree,banner,equipment
    try:
        assert time.monotonic()-began<120,state
        if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);player=u.GameplayStatics.get_player_character(world,0)
            pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView');banner=find('SchoolBanner');equipment=player.player_state.get_equipment_component()
            assert find('SkillViewTools').get_parent()==find('MiddleColumn')
            assert find('SkillViewTools').get_visibility()==u.SlateVisibility.COLLAPSED
            for name in ['HeaderLevel','SelectedSkillLevel']:
                assert str(find(name).get_text())=='技能等级 —'
                assert find(name+'Frame').get_visibility()==u.SlateVisibility.COLLAPSED
            for i in range(6):
                for name,pad in [('SkillShortcut'+str(i),16),(f'SkillNode_{i}_0',17)]:
                    fit=find(name).get_content();assert isinstance(fit,u.ScaleBox)
                    assert fit.slot.padding.left==pad and fit.stretch==u.Stretch.SCALE_TO_FIT
            assert find('AvailablePoints').get_parent()==find('ScreenCanvas')
            assert str(find('TreeHeading').get_text())=='技能专精'
            for size in [(1280,720),(1920,1080),(1000,1000)]:
                tree.fit_layout(u.Vector2D(*size));scale=find('ScreenCanvas').render_transform.scale
                assert abs(scale.x-scale.y)<.00001
                assert abs(sum(find(n).slot.get_size().x for n in ['LeftColumn','MiddleColumn','RightColumn'])*scale.x-size[0])<.2
                assert find('SkillViewTools').slot.get_position().y>find('TreeViewport').slot.get_position().y+find('TreeViewport').slot.get_size().y
            state['checks'].append('Three resolutions: uniform typography scale, full-width panels, tools outside pan viewport')
            for i in range(6):
                n=find('SkillShortcut'+str(i));n.on_clicked.broadcast()
                assert tree.selected_skill==i and find('SkillPageSwitcher').get_active_widget_index()==i
                assert str(find('HeaderSkillName').get_text())==str(n.definition.display_name)
                assert str(find('SelectedSkillName').get_text())==str(n.definition.display_name)
                assert '冷却' in str(find('SkillRichDescription').get_text())
                assert '<v ' in str(find('SkillRichDescription').get_text())
                assert 'x/x' not in str(find('SkillRichDescription').get_text())
                tree.toggle_description_mode();assert tree.detailed_description
                assert '操作与机制' in str(find('SkillRichDescription').get_text())
                assert '下一级效果 —' in str(find('SkillRichDescription').get_text())
                state.setdefault('definitions',[]).append({'name':str(n.definition.display_name),'use_level_damage':n.definition.use_level_damage})
                tree.toggle_description_mode();assert not tree.detailed_description
                assert not find('ShortcutLabel'+str(i))
                for k in range(1,6):
                    find(f'SkillNode_{i}_{k}').on_clicked.broadcast()
                    assert tree.selected_node_kind==k and tree.selected_skill==i
                    assert '待配置' in str(find('SkillRichDescription').get_text())
                    assert not find('LearnSkillButton').get_is_enabled()
            state['checks'].append('Six skills, all thirty placeholder nodes: synchronized headers/details; upgrades disabled; no bottom names')
            tree.select_node(0,0);tip=L.show_school_ui_test(player,0);assert tip;tip.remove_from_parent()
            assert '火焰' in str(find('SchoolName').get_text())
            assert str(find('SchoolSourceName').get_text())!='—'
            assert banner.displayed_school.has_school
            state['fire_text']=str(find('SkillRichDescription').get_text())
            assert '火焰基础伤害' in state['fire_text']
            assert '伤害预览 —' not in state['fire_text']
            tree.toggle_description_mode()
            stage('fire');return
        if time.monotonic()-stamp<1:return
        if state['stage']=='fire':
            shot('pie_fire');stage('select_branch');return
        if state['stage']=='select_branch':
            tree.select_node(0,2);stage('branch');return
        if state['stage']=='branch':
            shot('pie_branch');stage('clear');return
        if state['stage']=='clear':
            tree.zoom_at(.65,u.Vector2D(400,250));tree.pan_canvas(u.Vector2D(-100,50));tree.reset_view()
            assert find('SkillPageSwitcher').get_active_widget_index()==0
            equipment.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            assert str(find('SchoolName').get_text())=='未附魔' and str(find('SchoolSourceName').get_text())=='—'
            assert not banner.displayed_school.has_school
            state['checks'].append('Real equip/unequip synchronizes banner and school source; hidden tools, plain levels and icon insets verified')
            tree.select_node(0,0)
            state['neutral_text']=str(find('SkillRichDescription').get_text())
            assert state['neutral_text']!=state['fire_text']
            assert '火焰基础伤害' not in state['neutral_text']
            stage('neutral');return
        if state['stage']=='neutral':
            shot('pie_neutral');stage('finish');return
        if state['stage']=='finish':
            menu.show_character_page();menu.show_skills_page();assert L.find_presentation_widget(menu,'SkillTreeView')==tree
            state['checks'].append('Character/skills tab lifecycle preserved');finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)


