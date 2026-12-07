"""Production anvil: shared equipment preview, inventory snapshots/transfers and cleanup."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeReuse';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]}
pc=world=view=equipment=bag=preview=None
def check(value,label):
    assert value,label
    state['checks'].append(label)
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global pc,world,view,equipment,bag,preview,stamp
    try:
        assert time.monotonic()-start<100,state['stage']
        s=state['stage']
        if s=='start':level.editor_request_begin_play();state['stage']='open';return
        if s=='open' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            pawn.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,False)
            pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            pc.begin_service_interaction(anvil);view=pc.get_service_screen()
            check(isinstance(view,u.UmbraCharacterMenu),'Forge uses shared page lifecycle')
            stamp=time.monotonic();state['stage']='inspect';return
        if s=='inspect' and time.monotonic()-stamp>3:
            equipment=lib.find_presentation_widget(view,'ForgeEquipment');bag=lib.find_presentation_widget(view,'ForgeBackpack')
            check(equipment.get_class().get_path_name().startswith(('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment.','/Game/UI/Forge/WBP_ForgeEquipment.')),'Character equipment presentation reused')
            check(equipment.is_page_active() and equipment.get_editor_property('equipment_data_ready'),'Equipment active with real data')
            preview=equipment.get_preview_component()
            check(preview and preview.is_preview_active() and preview.get_render_target(),'Independent live character preview active')
            check(bag.get_editor_property('inventory_data_ready'),'Inventory snapshot ready')
            state['primary_values']={}
            for name in ['StrengthEntry','DexterityEntry','IntelligenceEntry','FaithEntry']:
                row=lib.find_presentation_widget(view,'ForgePrimaryAttributes.'+name)
                value=str(lib.find_presentation_widget(row,'StatValueText').get_text())
                state['primary_values'][name]=value
                check(value not in ('','—'),'Live primary attribute '+name)
            inv=pc.player_state.get_inventory_component();snapshot=inv.get_snapshot()
            check(bag.get_generated_slot_count()==snapshot.capacity,'All real capacity cells generated')
            for entry in snapshot.items:
                check(bag.get_inventory_slot(entry.slot_index).get_item_display().instance_id.to_string()==entry.instance_id.to_string(),'Snapshot identity matches cell '+str(entry.slot_index))
            check(not lib.find_presentation_widget(view,'InventoryHeading'),'Old backpack/equipment heading removed')
            for name in ['W_ButtonBrownSquare_1','W_ButtonBrownSquare_249','W_ButtonBrownSquare_356','W_ButtonBrownSquare_526','W_ButtonBrownSquare_678','W_ButtonBrownSquare_838']:
                check(bool(lib.find_presentation_widget(bag,name)),'Original backpack button '+name)
            # Exercise the same UI transfer methods used by right click/double click, in transient PIE only.
            slot=equipment.get_equipment_slot(u.UmbraEquipmentSlot.MAIN_HAND)
            if slot and not slot.has_item():
                for entry in snapshot.items:
                    if bag.request_equip_in_slot(entry.instance_id,u.UmbraEquipmentSlot.MAIN_HAND)==u.UmbraTransferResult.SUCCESS:break
            check(slot and slot.has_item(),'Main-hand fixture available')
            identity=slot.get_item_display().instance_id
            equipment.request_unequip_slot(slot)
            check(not slot.has_item() and any(e.instance_id.to_string()==identity.to_string() for e in inv.get_snapshot().items),'Unequip updates actual inventory and equipment views')
            check(bag.request_equip_in_slot(identity,u.UmbraEquipmentSlot.MAIN_HAND)==u.UmbraTransferResult.SUCCESS,'Re-equip through real backpack succeeds')
            check(slot.has_item() and slot.get_item_display().instance_id.to_string()==identity.to_string(),'Equipment view observes restored item')
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'pie-forge-reuse.png').as_posix()+'" -nosuffix')
            stamp=time.monotonic();state['stage']='close';return
        if s=='close' and time.monotonic()-stamp>2:
            pc.close_service_screen()
            check(not pc.get_service_screen() and not equipment.is_page_active(),'Closing service deactivates equipment')
            check(not preview.is_preview_active(),'Closing service stops preview capture')
            pc.toggle_character_menu();stamp=time.monotonic();state['stage']='character';return
        if s=='character' and time.monotonic()-stamp>2:
            check(pc.is_character_menu_open(),'Original character menu still opens after forge closes')
            active=[w for w in u.ObjectIterator(u.UmbraEquipmentMenu) if w.get_owning_player()==pc and w.is_page_active()]
            check(len(active)==1 and active[0]!=equipment,'Only original character menu equipment page active')
            check(active[0].get_preview_component().is_preview_active(),'Original character preview works after forge')
            pc.toggle_character_menu();level.editor_request_end_play();state['stage']='end';return
        if s=='end' and not level.is_in_play_in_editor():finish()
    except Exception:
        finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)

