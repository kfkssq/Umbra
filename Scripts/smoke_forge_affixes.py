"""Production anvil smoke test. Injected comparison values are UI fixtures, not crafting rules."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/globals().get('report_folder','ForgeAffixes');out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=view=bag=identity=None
def check(value,label):
    assert value,label
    state['checks'].append(label)
def find(path):return lib.find_presentation_widget(view,path)
def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def row(label,before,after,kind):
    r=u.UmbraForgeAffixChange();r.label=label;r.before=before;r.after=after;r.change=kind;return r
def tick(dt):
    global pc,world,view,bag,identity
    try:
        assert time.monotonic()-start<110,state['stage']
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='start':level.editor_request_begin_play();stage('open');return
        if s=='open' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);pawn=u.GameplayStatics.get_player_pawn(world,0)
            anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            pawn.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            pc.begin_service_interaction(anvil);view=pc.get_service_screen();bag=find('ForgeBackpack')
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages');stage('empty');return
        if s=='empty' and elapsed>3:
            for p in ['Masterwork','Temper']:check(find(p+'ItemFrame').get_visibility()==u.SlateVisibility.COLLAPSED,p+' empty rarity hidden')
            equipment=find('ForgeEquipment');check(equipment.get_class()==u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment').generated_class(),'Original equipment class preserved')
            root=find('ForgeEquipment.SizeBox_23');portrait=find('ForgeEquipment.SizeBox_60')
            check(abs(root.get_editor_property('height_override')-578*1300/426)<.1,'Equipment fills full allocated height at original width scale')
            check(portrait.get_editor_property('height_override')==1500,'Portrait size remains original')
            check(equipment.get_preview_component().is_preview_active(),'Live character preview active')
            if find('ForgeHeroInfo'):
                hero=find('ForgeHeroInfo')
                check(isinstance(hero,u.UmbraHeroInfo),'Native character identity binding reused')
                check(bool(find('ForgeHeroInfo.CharacterNameFit')),'Long character name uses fit container')
                check(find('ForgeBackpack.FilterAll').slot.get_size().y==32,'Inventory category buttons compact')
                expected_name=str(pc.player_state.get_editor_property('character_display_name')) or pc.player_state.get_player_name()
                check(str(find('ForgeHeroInfo.CharacterNameText').get_text())==expected_name,'Actual character display name')
                check(str(find('ForgeHeroInfo.CharacterClassText').get_text())==str(pc.player_state.get_editor_property('character_class_name')),'Actual class name')
                check(str(pc.player_state.get_progression_component().level) in str(find('ForgeHeroInfo.CharacterLevelText').get_text()),'Actual character level')
                check(str(find('ForgeHeroInfo.CharacterExperienceText').get_text()) not in ('','—'),'Actual experience value')
                check(find('ForgeEquipment.Image_40').get_visibility()==u.SlateVisibility.COLLAPSED,'Original equipment backing replaced locally')
                for p in ['Masterwork','Temper']:
                    for i in range(4):check(find(p+'CostFrame'+str(i)).get_visibility()==u.SlateVisibility.COLLAPSED,p+' material rarity hidden '+str(i))
            state['geometry']={'equipment':str(root.get_cached_geometry()),'wrapper':str(find('ForgeEquipmentScale').get_cached_geometry())}
            check(not view.show_affix_comparison(False,u.Guid(),[], 'invalid',False),'Reject empty identity')
            shot('01-empty');stage('select');return
        if s=='select' and elapsed>1:
            cell=next(bag.get_inventory_slot(i) for i in range(bag.get_generated_slot_count()) if bag.get_inventory_slot(i).has_item())
            identity=cell.get_item_display().instance_id;cell.request_selection();stage('selected');return
        if s=='selected' and elapsed>1:
            cell=bag.get_inventory_slot(bag.get_selected_slot_index());display=cell.get_item_display()
            data=u.UmbraItemTooltipDataBuilder.from_inventory(pc.player_state.get_inventory_component().get_snapshot(),cell.get_slot_index(),identity,display.item,pc.player_state.get_equipment_component(),False,u.UmbraEquipmentSlot.MAIN_HAND)
            state['source']={'result':str(data.result),'category':str(data.item_category),'name':str(data.display_name),'affixes':[[str(a.display_name),str(a.value_text)] for a in data.affix_entries]}
            check(find('MasterworkItemFrame').get_visibility()!=u.SlateVisibility.COLLAPSED,'Selected weapon rarity visible')
            check(find('MasterworkItemIcon').get_visibility()!=u.SlateVisibility.COLLAPSED,'Real selected weapon icon displayed')
            state['selected_name']=str(find('MasterworkItemTitle').get_text())
            check(find('MasterworkAffixList').get_children_count()>0,'Real item affixes populate comparison')
            for i,a in enumerate(data.affix_entries):
                actual=find('MasterworkAffixList').get_child_at(i)
                check(str(lib.find_presentation_widget(actual,'BeforeValue').get_text())==str(a.value_text),'Actual affix value '+str(i))
            shot('02-current-affixes');stage('inject_preview');return
        if s=='inject_preview' and elapsed>1:
            changes=[row('力量','+10','+13',u.UmbraForgeChangeKind.IMPROVED),row('暴击伤害','+20%','+20%',u.UmbraForgeChangeKind.UNCHANGED),row('敏捷','+15','+10',u.UmbraForgeChangeKind.REDUCED)]
            if find('ForgeHeroInfo'):changes.append(row('所有类型伤害','+10%','+15%',u.UmbraForgeChangeKind.IMPROVED))
            check(view.show_affix_comparison(False,identity,changes,'精铸预览 · 显示测试',False),'Masterwork preview accepts selected identity')
            stage('preview');return
        if s=='preview' and elapsed>1:
            first=find('MasterworkAffixList').get_child_at(0)
            check(str(lib.find_presentation_widget(first,'BeforeValue').get_text())=='+10','Before value retained')
            check(str(lib.find_presentation_widget(first,'AfterValue').get_text())=='+13','After value displayed')
            check(str(lib.find_presentation_widget(first,'ChangeMarker').get_text())=='↑','Improvement marker displayed')
            if find('ForgeHeroInfo'):
                check(find('MasterworkAffixList').get_children_count()==4,'Four comparison rows present')
                check(find('MasterworkAffixList').get_scroll_offset_of_end()<.1,'Four rows fit without scrolling')
            shot('03-masterwork-preview');stage('inject_temper');return
        if s=='inject_temper' and elapsed>1:
            find('TemperingButton').on_clicked.broadcast()
            changes=[row('暴击伤害','+20%','',u.UmbraForgeChangeKind.REMOVED),row('火焰伤害','','+18%',u.UmbraForgeChangeKind.ADDED)]
            check(view.show_affix_comparison(True,identity,changes,'回火完成 · 显示测试',True),'Tempering result accepts selected identity')
            stage('temper');return
        if s=='temper' and elapsed>1:
            check(str(find('TemperAfterHeading').get_text())=='本次结果','Result distinguished from preview')
            check(str(find('MasterworkComparisonStatus').get_text())=='精铸预览 · 显示测试','Pages keep separate comparisons')
            shot('04-temper-result');stage('details');return
        if s=='details' and elapsed>1:
            find('AttributesButton').on_clicked.broadcast()
            check(find('SecondaryAttributesDrawer').get_visibility()!=u.SlateVisibility.COLLAPSED,'Original attributes drawer works')
            find('CloseAttributesButton').on_clicked.broadcast()
            empty=next(bag.get_inventory_slot(i) for i in range(bag.get_generated_slot_count()) if not bag.get_inventory_slot(i).has_item())
            empty.request_selection();stage('clear');return
        if s=='clear' and elapsed>1:
            for p in ['Masterwork','Temper']:check(find(p+'ItemFrame').get_visibility()==u.SlateVisibility.COLLAPSED,p+' deselection hides rarity')
            check(not view.show_affix_comparison(True,identity,[], 'stale',True),'Reject stale result after deselection')
            check(str(find('TemperComparisonStatus').get_text())=='尚未放入物品','Stale result cleared')
            check(not find('UpgradeButton').get_is_enabled() and not find('TemperButton').get_is_enabled(),'Presentation does not enable unimplemented crafting')
            preview=find('ForgeEquipment').get_preview_component();pc.close_service_screen();check(not preview.is_preview_active(),'Closing releases preview')
            level.editor_request_end_play();stage('end');return
        if s=='end' and not level.is_in_play_in_editor():finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
