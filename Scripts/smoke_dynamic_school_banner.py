"""PIE: real read-only resolver, equip notifications, skill switches, shared MID and neutral fallback."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SchoolBannerDynamic';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};began=time.monotonic();stamp=began
world=player=pc=tree=banner=equipment=mid=menu=None
index=0
names=['Fire','Lightning','Cold','Radiant','Poison','Shadow']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(value):
    global stamp
    state['stage']=value;stamp=time.monotonic()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+str(out/(name+'.png')).replace('\\','/')+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,player,pc,tree,banner,equipment,mid,menu,index
    try:
        assert time.monotonic()-began<160,state
        if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);pc=u.GameplayStatics.get_player_controller(world,0)
            assert player and pc
            pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView');banner=lib.find_presentation_widget(tree,'SchoolBanner')
            assert isinstance(banner,u.UmbraSchoolBanner)
            equipment=player.player_state.get_equipment_component();equipment.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            tree.select_node(0,0);mid=banner.banner_mid;assert mid
            assert not banner.displayed_school.has_school
            assert mid.get_scalar_parameter_value('TintStrength')==0
            assert lib.find_presentation_widget(banner,'EmblemImage').get_visibility()==u.SlateVisibility.HIDDEN
            state['checks'].append('Neutral: original material colors and hidden emblem')
            stage('neutral');return
        if time.monotonic()-stamp<.6:return
        if state['stage']=='neutral':shot('pie_neutral');stage('equip');return
        if state['stage']=='equip':
            tree.select_node(0,0)
            tooltip=lib.show_school_ui_test(player,index);assert tooltip
            tooltip.remove_from_parent()
            # Same call stack: must already refresh through equipment event, before any tick/timer.
            actual=equipment.read_school(u.UmbraEquipmentSlot.MAIN_HAND)
            assert actual.has_school and banner.displayed_school.element==actual.element
            assert banner.displayed_school.has_school and banner.banner_mid==mid
            assert mid.get_scalar_parameter_value('TintStrength')==1
            assert lib.find_presentation_widget(banner,'EmblemImage').get_visibility()==u.SlateVisibility.HIT_TEST_INVISIBLE
            state['checks'].append(names[index]+': synchronous equip event; MID reused')
            stage('capture');return
        if state['stage']=='capture':
            shot('pie_'+names[index]);stage('next');return
        if state['stage']=='next':
            for skill in range(6):
                lib.find_presentation_widget(tree,'SkillShortcut'+str(skill)).on_clicked.broadcast()
                slot=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.slot_index==skill)
                expected=slot.read_view_state().school;shown=banner.displayed_school
                assert shown.has_school==expected.has_school
                if shown.has_school:assert shown.element==expected.element
                assert banner.banner_mid==mid
            index+=1
            if index<6:stage('equip');return
            tree.select_node(0,0);equipment.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            assert not banner.displayed_school.has_school and mid.get_scalar_parameter_value('TintStrength')==0
            state['checks'].append('All six skill buttons agree with existing HUD school selection; unequip immediate')
            menu.show_character_page();menu.show_skills_page()
            assert lib.find_presentation_widget(tree,'SchoolBanner').banner_mid==mid
            state['checks'].append('Menu tab lifecycle preserves dynamic material')
            finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
