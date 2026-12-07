"""PIE sorting/filtering regression using real inventory snapshots and shop entry."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};fixtures=[]
pc=world=menu=inv=storage=None

def check(v,s):
 assert v,s
 state['checks'].append(s)
def find(w,n):return L.find_presentation_widget(w,n)
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def cells(v):return sorted([v.get_inventory_slot(i) for i in range(v.get_generated_slot_count())],key=lambda c:(c.slot.get_editor_property('row'),c.slot.get_editor_property('column')))
def order(v):return [c.get_item_display() for c in cells(v) if c.has_item()]
def snapshot():return sorted((e.slot_index,e.instance_id.export_text(),e.instance.quantity) for e in storage.get_snapshot().items)
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'sorting-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def verify(v,prefix):
 before=snapshot();cap=v.get_generated_slot_count();state[prefix+' before']=before
 find(v,'SortByValueButton').on_clicked.broadcast();items=order(v)
 check(items[0].is_currency,prefix+' gold first')
 check([x.gold_value for x in items[1:]]==sorted([x.gold_value for x in items[1:]],reverse=True),prefix+' descending value')
 state[prefix+' all']=[(c.get_slot_index(),str(c.get_item_display().category),str(c.get_item_display().item)) for c in cells(v) if c.has_item()]
 find(v,'FilterArmor').on_clicked.broadcast();items=order(v)
 check(len(items)==2 and all(x.category==u.UmbraItemCategory.ARMOR for x in items),prefix+' armor filter')
 check(items[0].gold_value>items[1].gold_value,prefix+' filtered armor descending')
 check(all(c.get_visibility()==u.SlateVisibility.VISIBLE for c in cells(v)) and len(cells(v))==cap,prefix+' full grid retained')
 check(len(set((c.slot.get_editor_property('row'),c.slot.get_editor_property('column')) for c in cells(v)))==cap,prefix+' distinct cell positions')
 state[prefix+' disabled']=[(c.get_slot_index(),c.get_is_enabled(),c.get_editor_property('is_enabled')) for c in cells(v) if not c.get_is_enabled() or not c.get_editor_property('is_enabled')]
 check(sum(not c.get_editor_property('is_enabled') for c in cells(v))==len(before)-2,prefix+' hidden occupied cells reject interaction')
 find(v,'FilterAll').on_clicked.broadcast();find(v,'SortByTypeButton').on_clicked.broadcast();items=order(v)
 check([x.category for x in items]==[u.UmbraItemCategory.MISC,u.UmbraItemCategory.ARMOR,u.UmbraItemCategory.ARMOR,u.UmbraItemCategory.WEAPON,u.UmbraItemCategory.ACCESSORY,u.UmbraItemCategory.MATERIAL],prefix+' type order')
 check(all(c.get_is_enabled() for c in cells(v)),prefix+' switching all restores interaction')
 check(snapshot()==before,prefix+' identities quantities physical indices unchanged')
 for name,category in [('FilterArmor',u.UmbraItemCategory.ARMOR),('FilterWeapons',u.UmbraItemCategory.WEAPON),('FilterAccessories',u.UmbraItemCategory.ACCESSORY),('FilterMaterials',u.UmbraItemCategory.MATERIAL),('FilterOther',u.UmbraItemCategory.MISC)]:
  find(v,name).on_clicked.broadcast();v.notify_player_context_changed();check(all(x.category==category for x in order(v)) and len(order(v))==(2 if category==u.UmbraItemCategory.ARMOR else 1),prefix+' filter button and refresh '+name)
 find(v,'FilterAll').on_clicked.broadcast()

def tick(dt):
 global pc,world,menu,inv,storage
 try:
  s=state['stage'];elapsed=time.monotonic()-stamp
  assert time.monotonic()-start<180,s
  if s=='start':level.editor_request_begin_play();stage('open');return
  if s=='open' and level.is_in_play_in_editor() and elapsed>10:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);L.prepare_skill_test(world);pc.toggle_character_menu();u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages');stage('setup');return
  if s=='setup' and elapsed>2:
   menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu));inv=find(menu,'WBP_Inventory');storage=pc.player_state.get_inventory_component()
   for e in storage.get_snapshot().items:storage.remove_item(e.instance_id)
   gold=u.load_asset('/Game/Items/Currency/DA_Gold')
   for index,(category,lv,icon) in enumerate([(u.UmbraItemCategory.ARMOR,1,'armor'),(u.UmbraItemCategory.WEAPON,20,'daggers'),(u.UmbraItemCategory.ARMOR,10,'helmet'),(u.UmbraItemCategory.ACCESSORY,4,'neckless'),(u.UmbraItemCategory.MATERIAL,2,'anvil')]):
    d=u.new_object(u.UmbraItemDefinition);d.set_editor_properties(dict(display_name='排序测试'+str(index),item_category=category,item_level=lv,equipping_enabled=False,icon=u.load_asset('/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_'+icon)));fixtures.append(d)
    check(L.add_item_readability_fixture(storage,d,1),'Add sorting fixture '+str(index))
   check(L.add_item_readability_fixture(storage,gold,77),'Add gold fixture')
   verify(inv,'Character');inv.set_category_filter(u.UmbraItemCategory.ARMOR);stage('capture');return
  if s=='capture' and elapsed>1:
   shot('13-filtered-full-grid');stage('prepareall');return
  if s=='prepareall' and elapsed>1:
   inv.set_category_filter(u.UmbraItemCategory.UNKNOWN);inv.sort_by_value();stage('all');return
  if s=='all' and elapsed>1:
   shot('14-value-sort');stage('openshop');return
  if s=='openshop' and elapsed>1:
   pc.toggle_character_menu()
   pawn=u.GameplayStatics.get_player_pawn(world,0);merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags]);pawn.set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING);pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');stage('shop');return
  if s=='shop' and elapsed>2:
   view=pc.get_service_screen();player=find(view,'PlayerInventory');merchant=find(view,'MerchantInventory');verify(player,'Shop player')
   for v in [player,merchant]:
    for name in ['FilterAll','FilterArmor','FilterWeapons','FilterAccessories','FilterMaterials','FilterOther','SortByValueButton','SortByTypeButton']:
     button=find(v,name);check(isinstance(button.get_child_at(0),u.Image),'Icon '+v.get_name()+' '+name)
   for j,d in enumerate(fixtures):merchant.get_inventory_slot(j).set_item_definition(d,u.Guid())
   merchant.set_category_filter(u.UmbraItemCategory.ARMOR);check(len(order(merchant))==2,'Merchant preview filter');merchant.set_category_filter(u.UmbraItemCategory.UNKNOWN);merchant.sort_by_value();check(len(order(merchant))==5,'Merchant preview restores every item');check([x.gold_value for x in order(merchant)]==sorted([x.gold_value for x in order(merchant)],reverse=True),'Merchant preview value sort');stage('shopshot');return
  if s=='shopshot' and elapsed>1:shot('15-shop-icon-sort');stage('finish');return
  if s=='finish' and elapsed>1:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
