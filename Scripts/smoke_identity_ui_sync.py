"""PIE regression: persistent menu/sidebar, immediate identity/skills, merchant and trade rebinding."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'IdentityUISync'
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[]};phase='start';began=stamp=time.monotonic();cycle=0;frames=0;busy=False
def check(ok,label):
    assert ok,label
    report['checks'].append(label)
def widgets(cls):return list(u.WidgetLibrary.get_all_widgets_of_class(world,cls,False))
def find(w,name):return L.find_presentation_widget(w,name)
def resource(image):return image.get_editor_property('brush').get_editor_property('resource_object')
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def roots():return sorted(w.get_path_name() for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True))
def attached(w):
    names=roots()
    while w:
        if w.get_path_name() in names:return True
        w=w.get_outer()
    return False
def parties():
    rows={}
    for w in widgets(u.UmbraPartyEntry):
        if not attached(w):continue
        image=find(w,'PortraitImage')
        if not image:
            icon=find(w,'W_EnemyIcon_2')
            if icon:image=find(icon,'item_icon')
        if image:rows[w.get_path_name()]=str(resource(image))
    return rows
def identity():
    expected='Sparrow' if pc.get_active_character_index()==1 else 'Greystone'
    for h in widgets(u.UmbraHeroInfo):
        if not attached(h):continue
        check(str(find(h,'CharacterNameText').get_text())==expected,'Immediate name '+expected)
        texture=resource(find(h,'CharacterPortrait'))
        check(('T_SparrowFabPortrait' if expected=='Sparrow' else 'T_Greystone') in texture.get_name(),'Correct static portrait '+expected)
    for tree in widgets(u.UmbraSkillTreeView):
        if not attached(tree):continue
        for n in [find(tree,'SkillNode_%d_0'%i) for i in range(6)]:
            if isinstance(n,u.UmbraSkillTreeNode) and n.node_kind==0:
                slots=pc.player_state.initial_skill_slots
                expected_def=slots[n.skill_index].definition if n.skill_index<len(slots) else None
                check(n.definition==expected_def,'Tree definition '+str(n.skill_index)+' '+expected)
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def stage(name):
    global phase,stamp
    phase=name;stamp=time.monotonic()
def tick(dt):
    global world,pc,menu,cycle,frames,busy,before_roots,before_party,merchant,trade
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<180,phase
        if phase=='start':level.editor_request_begin_play();stage('wait');return
        if phase=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            L.prepare_skill_test(world);pc.remove_attribute_debug_panel();pc.toggle_character_menu()
            stage('menu');return
        if phase=='frames':
            check(roots()==before_roots,'Stable root widgets frame '+str(frames)+' cycle '+str(cycle))
            check(parties()==before_party,'Stable sidebar material frame '+str(frames)+' cycle '+str(cycle))
            if cycle<2 and frames<4:shot('switch-'+str(cycle)+'-frame-'+str(frames))
            frames+=1
            if frames>=8:stage('settle')
            return
        if time.monotonic()-stamp<1.5:return
        if phase=='menu':
            menu=next(w for w in widgets(u.UmbraCharacterMenu) if w.is_in_viewport())
            shot('greystone-before');stage('switch');return
        if phase=='switch':
            if cycle>=2:menu.show_skills_page()
            page=find(menu,'MainPageSwitcher').get_active_widget_index()
            before_roots=roots();before_party=parties()
            check(pc.switch_to_next_character(),'Switch cycle '+str(cycle))
            check(menu.is_in_viewport() and pc.is_character_menu_open(),'Same menu attached')
            check(find(menu,'MainPageSwitcher').get_active_widget_index()==page,'Active menu page preserved')
            identity();frames=0;stage('frames');return
        if phase=='settle':
            identity();shot('settled-'+str(cycle));cycle+=1
            if cycle<4:stage('switch');return
            pc.toggle_character_menu()
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            check(str(merchant.display_name)=='行商','World interaction merchant name')
            u.GameplayStatics.get_player_pawn(world,0).set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False)
            stage('dialogue');return
        if phase=='dialogue':
            pc.begin_service_interaction(merchant)
            check(str(find(pc.get_service_screen(),'DialoguePanelHeading').get_text())=='行商','Dialogue title')
            shot('merchant-dialogue');stage('trade');return
        if phase=='trade':
            pc.call_method('OpenServiceTrade');trade=pc.get_service_screen()
            check(isinstance(trade,u.UmbraTradeMenu),'Trade opened')
            check(str(find(trade,'DialoguePanelHeading').get_text())=='行商','Trade title')
            check(str(find(trade,'MerchantCaption').get_text())=='与行商交易','Trade caption')
            stage('trade-switch');return
        if phase=='trade-switch':
            before=roots();check(pc.switch_to_next_character(),'Switch inside trade')
            check(pc.get_service_screen()==trade and roots()==before,'Trade and HUD retained')
            check(str(find(trade,'PlayerName').get_text())=='Sparrow','Trade player name rebound')
            check('T_SparrowFabPortrait' in resource(find(trade,'PlayerPortrait')).get_name(),'Trade portrait rebound')
            stage('trade-back');return
        if phase=='trade-back':
            check(pc.switch_to_next_character(),'Return Greystone inside trade')
            check(pc.get_service_screen()==trade,'Trade instance retained on return')
            check('T_Greystone' in resource(find(trade,'PlayerPortrait')).get_name(),'Trade authored portrait restored')
            shot('merchant-trade');stage('done');return
        if phase=='done':finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
