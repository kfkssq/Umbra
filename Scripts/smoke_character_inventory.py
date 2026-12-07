"""PIE smoke for revised character sheet, real filtering and shared tooltip/value artwork."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=menu=hero=inv=tip=None
fixture=[]
def check(v,label):
    assert v,label
    state['checks'].append(label)
def find(w,path):return L.find_presentation_widget(w,path)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global pc,world,menu,hero,inv,tip
    try:
        assert time.monotonic()-start<150,state['stage']
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='start':level.editor_request_begin_play();stage('open');return
        if s=='open' and level.is_in_play_in_editor() and elapsed>10:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            L.prepare_skill_test(world)
            u.GameplayStatics.get_player_pawn(world,0).character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            pc.toggle_character_menu();stage('identity');return
        if s=='identity' and elapsed>2:
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
            hero=find(menu,'WBP_AttributeMenu.WBP_HeroInfo');inv=find(menu,'WBP_Inventory')
            check(isinstance(hero,u.UmbraHeroInfo),'Existing hero page uses native identity projection')
            state['class']=str(find(hero,'CharacterClassText').get_text());check(state['class']=='战士','PlayerState class shown')
            p=pc.player_state.get_progression_component()
            check(str(p.level) in str(find(hero,'CharacterLevelText').get_text()),'Real level shown')
            state['level_before']=p.level;state['experience_before']=p.experience
            p.grant_experience(p.get_required_experience()+25)
            check(inv.get_editor_property('inventory_data_ready'),'Character inventory ready')
            storage=pc.player_state.get_inventory_component()
            for i,(category,name) in enumerate([(u.UmbraItemCategory.ARMOR,'装备测试'),(u.UmbraItemCategory.WEAPON,'武器测试'),(u.UmbraItemCategory.ACCESSORY,'饰品测试'),(u.UmbraItemCategory.MATERIAL,'材料测试'),(u.UmbraItemCategory.MISC,'其他测试')]):
                d=u.new_object(u.UmbraItemDefinition);d.set_editor_properties(dict(display_name=name,item_category=category,equipping_enabled=False))
                identity=u.Guid();identity.import_text('(A=1985,B=11,C=24,D='+str(100+i)+')')
                fixture.append(d);check(storage.add_item(d,identity)==u.UmbraInventoryResult.SUCCESS,'Add transient '+name)
            stage('filter');return
        if s=='filter' and elapsed>.6:
            p=pc.player_state.get_progression_component()
            check(p.level>state['level_before'] and str(p.level) in str(find(hero,'CharacterLevelText').get_text()),'Level updates while menu open')
            check(str(p.experience) in str(find(hero,'CharacterExperienceText').get_text()),'Experience text updates')
            check(abs(find(hero,'CharacterExperienceBar').get_editor_property('percent')-p.experience/p.get_required_experience())<.001,'Experience bar uses real fraction')
            snap=pc.player_state.get_inventory_component().get_snapshot();before=[i.instance_id.export_text() for i in snap.items]
            for name,category in [('FilterArmor',u.UmbraItemCategory.ARMOR),('FilterWeapons',u.UmbraItemCategory.WEAPON),('FilterAccessories',u.UmbraItemCategory.ACCESSORY),('FilterMaterials',u.UmbraItemCategory.MATERIAL),('FilterOther',u.UmbraItemCategory.MISC)]:
                find(inv,name).on_clicked.broadcast()
                check(inv.category_filter==category,name+' button bound')
                idx=next(i.slot_index for i in snap.items if i.definition==fixture[['FilterArmor','FilterWeapons','FilterAccessories','FilterMaterials','FilterOther'].index(name)])
                check(inv.get_inventory_slot(idx).get_visibility()==u.SlateVisibility.VISIBLE,name+' includes matching item')
                for i in snap.items:
                    if i.definition in fixture and i.slot_index!=idx:check(inv.get_inventory_slot(i.slot_index).get_visibility()==u.SlateVisibility.COLLAPSED,name+' hides other category')
            find(inv,'FilterAll').on_clicked.broadcast()
            check(all(inv.get_inventory_slot(i).get_visibility()==u.SlateVisibility.VISIBLE for i in range(inv.get_inventory_capacity())),'All restores empty slots and original storage positions')
            check(before==[i.instance_id.export_text() for i in pc.player_state.get_inventory_component().get_snapshot().items],'Filtering does not mutate inventory')
            shot('01-character');stage('tooltip');return
        if s=='tooltip' and elapsed>1:
            tip=L.show_school_ui_test(u.GameplayStatics.get_player_pawn(world,0),0);check(bool(tip),'Shared tooltip fixture created')
            stage('tooltip_check');return
        if s=='tooltip_check' and elapsed>1:
            data=tip.get_tooltip_data();check(data.gold_value>0,'Actual item tooltip has gold value')
            check(str(find(tip,'ItemValueText').get_text()).replace(',','')==str(data.gold_value),'Tooltip formats shared appraisal')
            check(find(tip,'ValueSection').get_visibility()!=u.SlateVisibility.COLLAPSED,'Value footer visible')
            check('icon_moneygold' in find(tip,'ValueGoldIcon').get_editor_property('brush').export_text(),'Tooltip uses new coin art')
            state['tooltip_value']=data.gold_value;shot('02-tooltip');stage('shop');return
        if s=='shop' and elapsed>1:
            tip.hide_tooltip();tip.remove_from_parent();pc.toggle_character_menu()
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            u.GameplayStatics.get_player_pawn(world,0).set_actor_location(merchant.get_actor_location()+u.Vector(-100,0,96),False,False)
            pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');stage('trade_check');return
        if s=='trade_check' and elapsed>2:
            trade=pc.get_service_screen();check(trade and trade.get_class().get_name()=='WBP_Shop_C','Gideon opens revised trade screen')
            bag=find(trade,'PlayerInventory');check(bag.inventory_data_ready,'Trade uses actual player inventory')
            find(bag,'FilterAccessories').on_clicked.broadcast();check(bag.category_filter==u.UmbraItemCategory.ACCESSORY,'Trade accessory filter works')
            other=find(trade,'MerchantInventory');check(other.category_filter==u.UmbraItemCategory.UNKNOWN,'Merchant filter remains independent')
            find(bag,'FilterAll').on_clicked.broadcast();shot('03-trade');stage('trade_capture');return
        if s=='trade_capture' and elapsed>1:pc.close_service_screen();stage('forge');return
        if s=='forge' and elapsed>1:
            anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            u.GameplayStatics.get_player_pawn(world,0).set_actor_location(anvil.get_actor_location()+u.Vector(-100,0,96),False,False);pc.begin_service_interaction(anvil)
            stage('forge_check');return
        if s=='forge_check' and elapsed>1:
            forge=pc.get_service_screen();check(isinstance(forge,u.UmbraForgeMenu),'Real anvil opens forge')
            backpack=find(forge,'ForgeBackpack');check(backpack.inventory_data_ready,'Forge uses live inventory')
            find(backpack,'FilterMaterials').on_clicked.broadcast();check(backpack.category_filter==u.UmbraItemCategory.MATERIAL,'Forge material filter works')
            shot('04-forge-materials');stage('end');return
        if s=='end' and elapsed>1:pc.close_service_screen();finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)

