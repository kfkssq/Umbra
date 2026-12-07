"""Real PIE merchant catalog, drag/drop operation, gold balance and atomic exchange smoke."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=trade=merchant=bag=None
weapon=stone=None;payload='';initial_gold=0

def check(v,s):
 assert v,s
 state['checks'].append(s)
def find(w,n):return L.find_presentation_widget(w,n)
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def gold(snap):return sum(e.instance.quantity for e in snap.items if str(e.definition.definition_id)=='Currency.Gold')
def stockids(snap):return sorted((e.instance_id.export_text(),e.instance.quantity) for e in snap.items)
def totalgold():return gold(bag.get_snapshot())+gold(merchant.merchant_inventory.get_snapshot())
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def offercell(side):return find(trade,'MerchantOfferGrid' if side else 'PlayerOfferGrid').get_child_at(0)
def source(side,entry):return find(trade,'MerchantInventory' if side else 'PlayerInventory').get_inventory_slot(entry.slot_index)
def balance():find(trade,'BarterButton').on_clicked.broadcast()
def confirm():find(trade,'ConfirmTradeButton').on_clicked.broadcast()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'trade-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global pc,world,trade,merchant,bag,weapon,stone,payload,initial_gold
 try:
  s=state['stage'];elapsed=time.monotonic()-stamp
  assert time.monotonic()-start<220,s
  if s=='start':level.editor_request_begin_play();stage('open');return
  if s=='open' and level.is_in_play_in_editor() and elapsed>10:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);L.prepare_skill_test(world);bag=pc.player_state.get_inventory_component()
   check(L.add_item_readability_fixture(bag,u.load_asset('/Game/Items/Currency/DA_Gold'),5000),'Grant player test gold')
   merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
   pawn=u.GameplayStatics.get_player_pawn(world,0);pawn.set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
   pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');trade=pc.get_service_screen();u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages');stage('catalog');return
  if s=='catalog' and elapsed>2:
   check(isinstance(trade,u.UmbraTradeMenu),'Native trade menu active');snap=trade.get_merchant_stock()
   for cat,n in [(u.UmbraItemCategory.WEAPON,5),(u.UmbraItemCategory.ARMOR,5),(u.UmbraItemCategory.ACCESSORY,5),(u.UmbraItemCategory.MATERIAL,19)]:check(sum(e.definition.item_category==cat for e in snap.items)==n,'Merchant count '+str(cat))
   check(gold(snap)==10000,'Merchant initial gold 10000');check(all(e.instance.quantity==20 for e in snap.items if e.definition.item_category==u.UmbraItemCategory.MATERIAL),'All 19 stone kinds have 20 units')
   initial_gold=totalgold();weapon=next(e for e in snap.items if e.definition.item_category==u.UmbraItemCategory.WEAPON);stone=next(e for e in snap.items if e.definition.item_category==u.UmbraItemCategory.MATERIAL);payload=weapon.instance.export_text()
   before=stockids(merchant.merchant_inventory.get_snapshot())
   check(not L.drag_trade_item(source(True,weapon),offercell(False)),'Cross-side drop rejected')
   check(L.drag_trade_item(source(True,weapon),offercell(True)),'Drag merchant weapon into offer')
   check(len(trade.merchant_offer)==1,'Offer contains dragged weapon');check(stockids(merchant.merchant_inventory.get_snapshot())==before,'Preview does not remove stock')
   check(L.drag_trade_item(offercell(True),source(True,weapon)),'Drag offer back to merchant bag');check(len(trade.merchant_offer)==0,'Return removes quote line')
   check(L.drag_trade_item(source(True,weapon),offercell(True)),'Offer weapon again');balance()
   check(trade.get_offer_value(False)==trade.get_offer_value(True)>0,'Scales add exact player gold');check(len(trade.player_offer)==1,'One player gold line added');check(find(trade,'ConfirmTradeButton').get_is_enabled(),'Balanced quote enables confirm')
   stage('buyshot');return
  if s=='buyshot' and elapsed>1:shot('16-trade-balanced-buy');stage('buy');return
  if s=='buy' and elapsed>1:
   confirm();check(trade.last_result==u.UmbraTradeResult.SUCCESS,'Buy succeeds')
   state['purchase_ids']=stockids(bag.get_snapshot());state['expected_weapon']=weapon.instance_id.export_text()
   acquired=next(e for e in bag.get_snapshot().items if e.instance_id.export_text()==weapon.instance_id.export_text())
   check(acquired.instance.export_text()==payload,'Buy preserves complete generated payload and GUID');check(not any(e.instance_id.export_text()==weapon.instance_id.export_text() for e in merchant.merchant_inventory.get_snapshot().items),'Sold weapon removed from merchant');check(totalgold()==initial_gold,'Purchase conserves gold')
   check(L.drag_trade_item(source(False,acquired),offercell(False)),'Drag player weapon for sale');balance();check(trade.get_offer_value(False)==trade.get_offer_value(True)>0,'Scales add merchant gold for sale');confirm();check(trade.last_result==u.UmbraTradeResult.SUCCESS,'Sale succeeds');check(totalgold()==initial_gold,'Sale conserves gold')
   returned=next(e for e in merchant.merchant_inventory.get_snapshot().items if e.instance_id.export_text()==weapon.instance_id.export_text());check(returned.instance.export_text()==payload,'Sell-back preserves generated payload')
   check(trade.set_offer(True,stone.instance_id,2),'Set partial stone quote');balance();confirm();check(trade.last_result==u.UmbraTradeResult.SUCCESS,'Partial stack purchase succeeds')
   check(next(e.instance.quantity for e in merchant.merchant_inventory.get_snapshot().items if e.instance_id.export_text()==stone.instance_id.export_text())==18,'Merchant stone stack decremented by two');check(sum(e.instance.quantity for e in bag.get_snapshot().items if e.definition==stone.definition)==2,'Player receives exactly two stones');check(totalgold()==initial_gold,'Partial stack trade conserves gold')
   before_player=stockids(bag.get_snapshot());before_merchant=stockids(merchant.merchant_inventory.get_snapshot());trade.set_offer(True,returned.instance_id,1);pc.close_service_screen();check(stockids(bag.get_snapshot())==before_player and stockids(merchant.merchant_inventory.get_snapshot())==before_merchant,'Close cancels quote without mutation')
   pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');trade=pc.get_service_screen();stage('reopen');return
  if s=='reopen' and elapsed>2:
   check(next(e.instance.quantity for e in trade.get_merchant_stock().items if e.instance_id.export_text()==stone.instance_id.export_text())==18,'Reopen retains sold quantities without restock');check(next(e.instance.export_text() for e in trade.get_merchant_stock().items if e.instance_id.export_text()==weapon.instance_id.export_text())==payload,'Reopen never rerolls merchant stock')
   trade.set_offer(True,weapon.instance_id,1);balance();before=stockids(bag.get_snapshot())
   coin=next(e for e in merchant.merchant_inventory.get_snapshot().items if str(e.definition.definition_id)=='Currency.Gold');merchant.merchant_inventory.remove_item(coin.instance_id)
   confirm();check(trade.last_result==u.UmbraTradeResult.STALE,'Concurrent merchant change rejects stale quote');check(stockids(bag.get_snapshot())==before,'Stale quote never debits player')
   merchant.merchant_inventory.add_item(coin.definition,coin.instance_id);pc.close_service_screen();pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');trade=pc.get_service_screen();stage('stockshot');return
  if s=='stockshot' and elapsed>2:shot('17-merchant-stock');stage('finish');return
  if s=='finish' and elapsed>1:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
