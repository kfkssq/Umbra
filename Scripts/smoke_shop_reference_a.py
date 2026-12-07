"""Rendered real merchant entry and live inventory checks; no persistent gameplay edits."""
import unreal as u
import json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopReferenceA'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic()
state={'stage':'start','checks':[]}
pc=world=view=inventory=player_view=merchant_view=None
temporary=None
hud_states=[]

def check(value,label):
    assert value,label
    state['checks'].append(label)

def finish(error=''):
    if temporary and inventory: inventory.remove_item(temporary)
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global stamp,pc,world,view,inventory,player_view,merchant_view,temporary
    try:
        assert time.monotonic()-start<120,state['stage']
        s=state['stage']
        if s=='start':
            bp=u.load_asset('/Game/UI/Shop/WBP_Shop')
            for width,height in [(1920,1080),(1280,720)]:
                assert lib.render_service_screen(bp,str(out/f'shop-a-{width}.png'),u.Vector2D(width,height))
            level.editor_request_begin_play();state['stage']='prepare';return
        if s=='prepare' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            pawn.set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False)
            pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            for class_name in ['WBP_CombatHUD_C','WBP_SkillBar_C']:
                roots=[w for w in u.ObjectIterator(u.UserWidget) if w.get_owning_player()==pc and w.get_class().get_name()==class_name and w.is_in_viewport()]
                if class_name=='WBP_CombatHUD_C':assert roots
                # Embedded skill bars inherit CombatHUD visibility; only viewport roots have their own policy.
                for hud in roots:hud_states.append((hud,hud.get_visibility()))
            pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade')
            view=pc.get_service_screen()
            check(view and view.get_class().get_name()=='WBP_Shop_C','Gideon opens updated shop')
            inventory=pc.player_state.get_inventory_component()
            player_view=lib.find_presentation_widget(view,'PlayerInventory')
            merchant_view=lib.find_presentation_widget(view,'MerchantInventory')
            stamp=time.monotonic();state['stage']='inspect';return
        if s=='inspect' and time.monotonic()-stamp>3:
            state['hud_diagnostic']=[{'name':h.get_path_name(),'visibility':str(h.get_visibility()),'original':str(v)} for h,v in hud_states]
            state['service_active']=str(pc.get_service_screen())
            for name in ['PartyPortraitFrame1Scale','PartyPortraitFrame2Scale']:
                check(lib.find_presentation_widget(view,name).get_visibility()==u.SlateVisibility.COLLAPSED,name+' hides unassigned companion')
            check(all(h.get_visibility()==u.SlateVisibility.COLLAPSED for h,_ in hud_states),'Shop hides combat HUD and skill bar through dialogue transition')
            for name in ['PlayerOfferGrid','MerchantOfferGrid']:
                check(lib.find_presentation_widget(view,name).get_parent().get_name()=='ReferenceALayout',name+' is fixed without a ScrollBox')
            snap=inventory.get_snapshot()
            check(player_view.get_generated_slot_count()==snap.capacity,'Player capacity uses authoritative inventory')
            for item in snap.items:
                cell=player_view.get_inventory_slot(item.slot_index)
                assert cell.has_item() and cell.get_item_display().instance_id.export_text()==item.instance_id.export_text(), (item.slot_index,cell.has_item(),cell.get_item_display().instance_id.export_text(),item.instance_id.export_text())
            check(True,'All occupied cells retain authoritative identities')
            empty=0
            for i in range(snap.capacity):
                cell=player_view.get_inventory_slot(i)
                if not cell.has_item():
                    assert lib.find_presentation_widget(cell,'RarityFrame').get_visibility()==u.SlateVisibility.COLLAPSED
                    empty+=1
            check(empty>0,'Empty player cells have no rarity frame')
            check(merchant_view.get_generated_slot_count()==78,'Merchant reuses six-column inventory layout')
            for i in range(78):
                cell=merchant_view.get_inventory_slot(i)
                assert not cell.has_item()
                assert lib.find_presentation_widget(cell,'RarityFrame').get_visibility()==u.SlateVisibility.COLLAPSED
            check(True,'Merchant cells independent and empty without rarity borders')
            for name in ['PlayerOfferGrid','MerchantOfferGrid']:
                grid=lib.find_presentation_widget(view,name)
                assert grid.get_children_count()==18
                for cell in grid.get_all_children():
                    assert not cell.has_item()
                    assert lib.find_presentation_widget(cell,'RarityFrame').get_visibility()==u.SlateVisibility.COLLAPSED
            check(True,'Both middle offers have 18 empty cells without rarity borders')
            check(lib.find_presentation_widget(view,'BarterButton').get_is_enabled(),'Small scales image is an enabled barter button')
            for name in ['PlayerHeader','MerchantHeader','PlayerInventoryFrame','MerchantInventoryFrame','GoldRowFrame']:
                check(isinstance(lib.find_presentation_widget(view,name).get_parent().get_parent(),u.ScaleBox),name+' uses a frame ScaleBox')
            gold=sum(e.instance.quantity for e in snap.items if str(e.definition.definition_id)=='Currency.Gold')
            check(str(lib.find_presentation_widget(player_view,'GoldText').get_text()).replace(',','')==str(gold),'Player gold reads authoritative currency stacks')
            check(str(lib.find_presentation_widget(merchant_view,'GoldText').get_text())=='0','Empty merchant preview gold displays zero')
            check(not lib.find_presentation_widget(view,'ConfirmTradeButton').get_is_enabled(),'Unimplemented settlement disabled')
            confirm=lib.find_presentation_widget(view,'ConfirmTradeButton').slot
            footer=lib.find_presentation_widget(view,'ShopBottomFrameScale').slot
            check(confirm.get_position().y+confirm.get_size().y<=footer.get_position().y,'Confirm button inside offer area above decorative footer')
            for name in ['PlayerOfferDividerScale','MerchantOfferDividerScale']:
                check(lib.find_presentation_widget(view,name) is not None,name+' separates inventory and offer')
            check(not player_view.allow_item_transfers,'Shop prevents accidental equipment transfers')
            state['capacity']=snap.capacity;state['items']=len(snap.items)
            assert snap.items,'Need an existing definition for live update test'
            temporary=u.Guid()
            temporary.import_text('(A=18371,B=28462,C=39182,D=9987123)')
            check(inventory.add_item(snap.items[0].definition,temporary)==u.UmbraInventoryResult.SUCCESS,'Transient inventory item added')
            stamp=time.monotonic();state['stage']='update';return
        if s=='update' and time.monotonic()-stamp>1:
            entry=next(x for x in inventory.get_snapshot().items if x.instance_id.export_text()==temporary.export_text())
            check(player_view.get_inventory_slot(entry.slot_index).get_item_display().instance_id.export_text()==temporary.export_text(),'Open shop refreshes after authoritative inventory change')
            inventory.remove_item(temporary);temporary=None
            check(not player_view.get_inventory_slot(entry.slot_index).has_item(),'Removal refreshes open shop')
            if not any(str(e.definition.definition_id)=='Currency.Gold' for e in inventory.get_snapshot().items):
                temporary=u.Guid();temporary.import_text('(A=18371,B=28462,C=39182,D=9987124)')
                assert inventory.add_item(u.load_asset('/Game/Items/Currency/DA_Gold'),temporary)==u.UmbraInventoryResult.SUCCESS
                check(str(lib.find_presentation_widget(player_view,'GoldText').get_text())=='1','Gold row refreshes after receiving real gold')
                inventory.remove_item(temporary);temporary=None
                check(str(lib.find_presentation_widget(player_view,'GoldText').get_text())=='0','Gold row refreshes after removing gold')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'pie-shop-a.png').as_posix()+'" -nosuffix')
            stamp=time.monotonic();state['stage']='shot';return
        if s=='shot' and time.monotonic()-stamp>2:
            pc.close_service_screen();check(not pc.get_service_screen(),'Merchant screen closes normally')
            check(all(h.get_visibility()==v for h,v in hud_states),'Closing shop restores original HUD visibility')
            level.editor_request_end_play();state['stage']='end';return
        if s=='end' and not level.is_in_play_in_editor():finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
