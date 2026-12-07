"""Verify real skill-tree modes and shared percentage tooltips without saving assets."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillCopyRevision'
out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
started=time.monotonic(); stamp=started; stage='start'; step=0
state={'cases':[]}; world=pc=tree=menu=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def find(n): return L.find_presentation_widget(tree,n)
def shot(name): u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'result.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,tree,menu,stage,stamp,step
    try:
        assert time.monotonic()-started<180,stage
        if stage=='start':
            level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView')
            for i in range(6):
                tree.select_node(i,0)
                if tree.detailed_description:tree.toggle_description_mode()
                compact=str(find('SkillRichDescription').get_text())
                assert '来源：' not in compact and '下一级：' in compact,compact
                assert '百分点' not in compact,compact
                tree.toggle_description_mode()
                detailed=str(find('SkillRichDescription').get_text())
                assert '来源：' in detailed,detailed
                assert '以上为来源伤害' not in compact+detailed
                assert '打击' not in compact+detailed
                if i==2:assert '钝击' in compact+detailed
                if i==5:
                    assert '\n<v ' in compact.split('下一级：')[1]
                    assert '攻击速度增益：10% → 15%' in compact
                if i==0:assert '140%' in detailed
                if i==2:assert '185%' in detailed
                assert '下一级：' in detailed
                state['cases'].append({'skill':i,'compact':compact,'detailed':detailed})
            tree.toggle_description_mode();tree.select_node(0,0)
            stage='compact';stamp=time.monotonic();return
        if time.monotonic()-stamp<1.5:return
        if stage=='compact':
            shot('tree_compact');stage='select_focus';stamp=time.monotonic();return
        if stage=='select_focus':
            tree.select_node(5,0);stage='focus';stamp=time.monotonic();return
        if stage=='focus':
            text=str(find('SkillRichDescription').get_text());assert '%</>' in text and '攻击速度提高' in text,text
            shot('tree_focus');stage='select_guard';stamp=time.monotonic();return
        if stage=='select_guard':
            tree.select_node(3,0);stage='guard';stamp=time.monotonic();return
        if stage=='guard':
            shot('tree_guard');stage='select_detailed';stamp=time.monotonic();return
        if stage=='select_detailed':
            tree.select_node(0,0);tree.toggle_description_mode();stage='detailed';stamp=time.monotonic();return
        if stage=='detailed':
            shot('tree_detailed');stage='select_recovery';stamp=time.monotonic();return
        if stage=='select_recovery':
            tree.select_node(4,0);stage='recovery';stamp=time.monotonic();return
        if stage=='recovery':
            shot('tree_recovery');stage='finish';stamp=time.monotonic();return
        if stage=='close_menu':
            pc.toggle_character_menu();stage='hover';stamp=time.monotonic();return
        if stage=='hover':
            slots=sorted([w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.get_owning_player()==pc],key=lambda w:w.slot_index)
            slot=slots[5]
            for candidate in [slot,L.find_presentation_widget(slot,'SizeBox_0'),L.find_presentation_widget(slot,'ContentBorder'),L.find_presentation_widget(slot,'W_Item_Slot.item_icon')]:
                if not candidate:continue
                geo=candidate.get_paint_space_geometry();size=u.SlateLibrary.get_local_size(geo)
                if size.x>0 and size.y>0:break
            assert size.x>0 and size.y>0
            pixel,_=u.SlateLibrary.local_to_viewport(world,geo,u.Vector2D(size.x*.5,size.y*.5))
            pc.set_mouse_location(int(pixel.x),int(pixel.y));stage='tooltip';stamp=time.monotonic();return
        if stage=='tooltip':
            tips=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillTooltip,False) if w.get_owning_player()==pc and w.is_in_viewport()]
            if not tips:
                stage='hover';stamp=time.monotonic();return
            text=str(L.find_presentation_widget(tips[0],'DescriptionText').get_text())
            assert '攻击速度提高' in text and '%' in text and '百分点' not in text,text
            state['tooltip']=text;shot('focus_tooltip');stage='finish';stamp=time.monotonic();return
        if stage=='finish':finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
