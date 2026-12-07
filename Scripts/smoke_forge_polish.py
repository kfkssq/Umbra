"""Exercise final forge navigation and reused data through the production anvil."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/globals().get('report_folder','ForgePolish')
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=view=equipment=preview=None
def check(v,label):
    assert v,label
    state['checks'].append(label)
def find(path):return lib.find_presentation_widget(view,path)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global pc,world,view,equipment,preview
    try:
        assert time.monotonic()-start<110,state['stage']
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='start':level.editor_request_begin_play();stage('open');return
        if s=='open' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);pawn=u.GameplayStatics.get_player_pawn(world,0)
            anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            pawn.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            pc.begin_service_interaction(anvil);view=pc.get_service_screen();check(isinstance(view,u.UmbraForgeMenu),'Anvil opens forge navigation class')
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages');stage('inspect');return
        if s=='inspect' and elapsed>3:
            check(find('ForgePageSwitcher').get_active_widget_index()==0,'Masterworking initially selected')
            check(find('SecondaryAttributesDrawer').get_visibility()==u.SlateVisibility.COLLAPSED,'Details initially hidden')
            state['name']=str(find('ForgeCharacterName').get_text());state['level']=str(find('ForgeCharacterLevel').get_text())
            check(bool(state['name']) and str(pc.player_state.get_progression_component().level) in state['level'],'Name and actual level displayed')
            equipment=find('ForgeEquipment');preview=equipment.get_preview_component()
            check(equipment.is_page_active() and preview.is_preview_active(),'Equipment preview active')
            check(find('ForgeBackpack').get_editor_property('inventory_data_ready'),'Real inventory remains connected')
            if find('ForgeWorkbenchSharedFrameScale'):
                check(equipment.get_class()==u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment').generated_class(),'Exact original equipment class referenced')
                check(bool(find('ForgeBackpack.InventoryFooterFrame')),'Separate inventory footer frame exists')
                state['gold']=str(find('ForgeBackpack.GoldText').get_text());state['capacity']=str(find('ForgeBackpack.CapacityText').get_text())
                check(state['gold'] not in ('','—') and str(find('ForgeBackpack').get_inventory_capacity()) in state['capacity'],'Footer displays real gold and inventory capacity')
            for name in ['StrengthEntry','DexterityEntry','IntelligenceEntry','FaithEntry']:
                check(str(find('ForgePrimaryAttributes.'+name+'.StatValueText').get_text()) not in ('','—'),'Primary '+name)
            check(not find('UpgradeButton').get_is_enabled() and not find('TemperButton').get_is_enabled(),'No crafting transaction enabled')
            shot('01-masterworking');stage('temper');return
        if s=='temper' and elapsed>1:
            find('TemperingButton').on_clicked.broadcast();check(find('ForgePageSwitcher').get_active_widget_index()==1,'Tempering switch succeeds');stage('temper_capture');return
        if s=='temper_capture' and elapsed>1:
            shot('02-tempering');stage('details');return
        if s=='details' and elapsed>1:
            find('AttributesButton').on_clicked.broadcast();check(find('SecondaryAttributesDrawer').get_visibility()!=u.SlateVisibility.COLLAPSED,'Attributes opens left drawer')
            check(find('SecondaryAttributes').get_class().get_path_name().startswith('/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatInfo.'),'Original secondary attribute WBP reused')
            state['attack_power']=str(find('SecondaryAttributes.AttackPower.StatValueText').get_text())
            check(state['attack_power'] not in ('','—'),'Secondary combat data bound')
            stage('details_capture');return
        if s=='details_capture' and elapsed>1:
            shot('03-attributes');stage('close');return
        if s=='close' and elapsed>1:
            find('CloseAttributesButton').on_clicked.broadcast();check(find('SecondaryAttributesDrawer').get_visibility()==u.SlateVisibility.COLLAPSED,'Details close succeeds')
            find('MasterworkingButton').on_clicked.broadcast();check(find('ForgePageSwitcher').get_active_widget_index()==0,'Masterworking restored')
            pc.close_service_screen();check(not equipment.is_page_active() and not preview.is_preview_active(),'Closing releases equipment preview')
            pc.begin_service_interaction(next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags]))
            check(pc.get_service_screen() is not None,'Anvil can reopen');pc.close_service_screen();level.editor_request_end_play();stage('end');return
        if s=='end' and not level.is_in_play_in_editor():finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
