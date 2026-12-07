import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=trade=merchant=weapon=None

def check(v,s):
 assert v,s
 state['checks'].append(s)
def find(n):return L.find_presentation_widget(trade,n)
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def mark(s):u.log('TRADE_AUDIO_MARK '+s)
def hidden():check(find('TradeStatus').get_visibility()==u.SlateVisibility.COLLAPSED and str(find('TradeStatus').get_text())=='','Center message remains empty and collapsed '+state['stage'])
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'trade-feedback-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global pc,world,trade,merchant,weapon
 try:
  s=state['stage'];elapsed=time.monotonic()-stamp
  assert time.monotonic()-start<150,s
  if s=='start':level.editor_request_begin_play();stage('open');return
  if s=='open' and level.is_in_play_in_editor() and elapsed>10:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);L.prepare_skill_test(world)
   L.add_item_readability_fixture(pc.player_state.get_inventory_component(),u.load_asset('/Game/Items/Currency/DA_Gold'),5000)
   merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags]);pawn=u.GameplayStatics.get_player_pawn(world,0);pawn.set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
   u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');mark('open');pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');trade=pc.get_service_screen();stage('balance_fail');return
  if s=='open' or elapsed<1:return
  hidden()
  if s=='balance_fail':mark('balance_failure');find('BarterButton').on_clicked.broadcast();check(trade.last_result==u.UmbraTradeResult.INVALID_OFFER,'Empty balance fails');stage('confirm_fail');return
  if s=='confirm_fail':mark('local_confirm_failure');trade.confirm_trade();check(trade.last_result==u.UmbraTradeResult.UNBALANCED,'Invalid confirmation fails');stage('balance_ok');return
  if s=='balance_ok':
   weapon=next(e for e in trade.get_merchant_stock().items if e.definition.item_category==u.UmbraItemCategory.WEAPON);trade.set_offer(True,weapon.instance_id,1);mark('balance_success');find('BarterButton').on_clicked.broadcast();check(trade.last_result==u.UmbraTradeResult.READY,'Balance succeeds');stage('confirm_ok');return
  if s=='confirm_ok':mark('confirm_success');find('ConfirmTradeButton').on_clicked.broadcast();check(trade.last_result==u.UmbraTradeResult.SUCCESS,'Trade succeeds');stage('prepare_stale');return
  if s=='prepare_stale':
   weapon=next(e for e in trade.get_merchant_stock().items if e.definition.item_category==u.UmbraItemCategory.WEAPON);trade.set_offer(True,weapon.instance_id,1);mark('second_balance');trade.balance_offers();merchant.merchant_inventory.move_item(weapon.instance_id,90);stage('confirm_stale');return
  if s=='confirm_stale':mark('server_confirm_failure');find('ConfirmTradeButton').on_clicked.broadcast();check(trade.last_result==u.UmbraTradeResult.STALE,'Stale confirmation fails');stage('shot');return
  if s=='shot':mark('end');u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages');u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'18-trade-no-message.png').as_posix()+'" -nosuffix');stage('finish');return
  if s=='finish':finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
