"""M6 real-menu regression. Fixtures live in PIE only; never save gameplay assets."""
import unreal as u,time,json,traceback,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SkillTreeAcceptance';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
files=list((root/'Content/UI/Skills').glob('*.uasset'))+list((root/'Content/Skills/Greystone').glob('DA_*.uasset'))
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
state={'stage':'start','checks':[],'schools':[]};began=stamp=time.monotonic();index=0
names=['火焰','闪电','寒冷','神圣','毒素','暗影']
world=pc=player=menu=tree=banner=mid=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def find(n):return L.find_presentation_widget(tree,n)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def check(v,label):
    assert v,label
    if label not in state['checks']:state['checks'].append(label)
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    state['source_assets_unchanged']=all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,player,menu,tree,banner,mid,index
    try:
        assert time.monotonic()-began<150,state
        if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);player=u.GameplayStatics.get_player_character(world,0)
            pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView');banner=find('SchoolBanner');mid=banner.banner_mid
            check(mid is not None,'Banner MID exists')
            stage('equip');return
        if time.monotonic()-stamp<.7:return
        if state['stage']=='equip':
            tree.select_node(0,0)
            if tree.detailed_description:tree.toggle_description_mode()
            tip=L.show_school_ui_test(player,index);assert tip;tip.remove_from_parent()
            text=str(find('SkillRichDescription').get_text())
            check(names[index]+'基础伤害' in text,'All six schools refresh typed damage immediately')
            check(str(find('SchoolName').get_text())==names[index]+'学派','All six schools refresh banner title immediately')
            check(banner.banner_mid==mid,'Same banner MID reused across equipment/selection changes')
            check(banner.displayed_school.has_school,'Equipped main-hand school is shown')
            state['schools'].append({'name':names[index],'description':text,'element':str(banner.displayed_school.element)})
            for skill in range(6):
                tree.select_node(skill,0)
                check(str(find('HeaderSkillName').get_text())==str(find('SkillShortcut'+str(skill)).definition.display_name),'Six skill headers stay synchronized under each school')
                for node in range(1,6):
                    tree.select_node(skill,node)
                    check('待配置' in str(find('SkillRichDescription').get_text()),'All branch descriptions stay placeholders under each school')
                    check(not find('LearnSkillButton').get_is_enabled(),'No placeholder upgrade is enabled')
                if skill in [3,5]:check(not banner.displayed_school.has_school,'Guard and BattleFocus exclude school decoration')
            tree.select_node(0,0);stage('school_shot');return
        if state['stage']=='school_shot':shot('school_'+str(index));stage('next_school');return
        if state['stage']=='next_school':
            index+=1
            if index<6:stage('equip');return
            tree.toggle_description_mode();stage('scroll_end');return
        if state['stage']=='scroll_end':
            find('SkillDescriptionScroll').scroll_to_end();stage('scroll_check');return
        if state['stage']=='scroll_check':
            check(find('SkillDescriptionScroll').get_scroll_offset()>0,'Detailed description genuinely scrolls')
            shot('detail_bottom');stage('switch');return
        if state['stage']=='switch':
            tree.select_node(2,0)
            check(find('SkillDescriptionScroll').get_scroll_offset()==0,'Changing skill resets description scroll')
            find('SkillDescriptionScroll').scroll_to_end();stage('mode');return
        if state['stage']=='mode':
            tree.toggle_description_mode()
            check(find('SkillDescriptionScroll').get_scroll_offset()==0,'Changing description mode resets scroll')
            for repeat in range(5):
                pc.toggle_character_menu();pc.toggle_character_menu();menu.show_skills_page()
                tree=L.find_presentation_widget(menu,'SkillTreeView');tree.select_node(repeat,0)
            check(str(find('HeaderSkillName').get_text())==str(find('SkillShortcut4').definition.display_name),'Five menu close/open cycles retain working selection')
            tree.select_node(0,0);player.player_state.get_equipment_component().unequip(u.UmbraEquipmentSlot.MAIN_HAND)
            banner=find('SchoolBanner')
            check(not banner.displayed_school.has_school and str(find('SchoolName').get_text())=='未附魔','Unequip after reopen restores neutral banner')
            check('暗影基础伤害' not in str(find('SkillRichDescription').get_text()),'Unequip after reopen removes stale elemental description')
            stage('neutral');return
        if state['stage']=='neutral':shot('neutral_final');stage('finish');return
        if state['stage']=='finish':finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
