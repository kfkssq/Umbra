"""Normal live table deaths -> ground -> pickup -> equip for all six qualities.
Only the test player's level/attributes and cloned enemy scatter/AI are isolated.
No quality, affix, template, drop chance or source rank is forced or saved.
"""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SixRarity';out.mkdir(exist_ok=True)
N=u.UmbraEquipmentNetworkTestLibrary;L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
started=time.monotonic();state={'stage':'start','kills':0,'cases':{},'ground_qualities':{},'no_equipment_ground':0}
player=owner=bag=eq=world=None;enemies=[];anchor=None
def ok(value):return (value[0] if isinstance(value,tuple) else value)==u.UmbraTransferResult.SUCCESS
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global player,owner,bag,eq,world,enemies,anchor
 try:
  assert time.monotonic()-started<600,'PIE timed out'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);owner=player.player_state
   bag=owner.get_inventory_component();eq=owner.get_equipment_component()
   owner.get_progression_component().grant_experience(1000000)
   for name,points in (('STRENGTH',70),('DEXTERITY',45),('INTELLIGENCE',35),('FAITH',35)):
    owner.get_progression_component().allocate_primary(getattr(u.UmbraPrimaryAttribute,name),points)
   L.set_skill_test_attribute(player,'MaxHealth',100000.);L.set_skill_test_attribute(player,'Health',100000.)
   enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter));assert enemies
   for enemy in enemies:
    controller=enemy.get_controller()
    if controller and isinstance(controller,u.AIController) and controller.brain_component:
     controller.brain_component.stop_logic('Six quality isolated loot fixture')
   for drop in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem):drop.destroy_actor()
   u.SystemLibrary.execute_console_command(world,'RebuildNavigation')
   state['stage']='navigation';state['stamp']=time.monotonic();return
  if state['stage']=='navigation':
   if time.monotonic()-state['stamp']<5:return
   assert time.monotonic()-state['stamp']<60,'No navigable test ground after rebuild'
   for candidate in [player.get_actor_location()]+[e.get_actor_location() for e in enemies]:
    anchor=u.NavigationSystemV1.project_point_to_navigation(world,candidate,None,None,u.Vector(250,250,500))
    if anchor is not None:
     state['fixture_anchor']=[anchor.x,anchor.y,anchor.z];state['stage']='farm';return
   return
  if state['stage']=='farm':
   for _ in range(6):
    assert state['kills']<6000,'No six natural qualities within 6000 deaths'
    template=enemies[state['kills']%len(enemies)]
    enemy=N.spawn_enemy_for_loot_test(template);assert enemy
    enemy.set_actor_location(anchor+u.Vector(0,0,100),False,True)
    for prop in ('loot_table','loot_item_level','loot_source_tags'):enemy.set_editor_property(prop,template.get_editor_property(prop))
    enemy.set_editor_property('loot_scatter_radius',400.)
    assert N.kill_enemy_for_loot_test(enemy);state['kills']+=1
    equipment_count=0
    for drop in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem):
     item=drop.get_item_instance();definition=item.definition
     if definition.item_category in (u.UmbraItemCategory.MATERIAL,u.UmbraItemCategory.CURRENCY):drop.destroy_actor();continue
     equipment_count+=1;quality=str(item.rarity);state['ground_qualities'][quality]=state['ground_qualities'].get(quality,0)+1
     if quality in state['cases']:drop.destroy_actor();continue
     payload=item.export_text();identifier=item.instance_id.to_string();slot=definition.get_allowed_equipment_slots()[0]
     player.set_actor_location(drop.get_actor_location()+u.Vector(0,0,100),False,True)
     assert drop.try_pickup(u.GameplayStatics.get_player_controller(world,0))==u.UmbraPickupResult.SUCCESS
     carried=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==identifier)
     assert carried.instance.export_text()==payload
     tip=u.UmbraItemTooltipDataBuilder.from_inventory(bag.get_snapshot(),carried.slot_index,item.instance_id,definition,eq,False,slot)
     assert tip.valid and tip.rarity==item.rarity
     old=next((e for e in eq.get_snapshot().items if e.slot==slot),None)
     if old:assert ok(owner.unequip_to_inventory(slot,old.instance_id))
     assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
     equipped=next(e for e in eq.get_snapshot().items if e.instance_id.to_string()==identifier)
     assert equipped.instance.export_text()==payload
     gear_tip=u.UmbraItemTooltipDataBuilder.from_equipment(eq.get_snapshot(),slot,item.instance_id,definition,eq)
     assert gear_tip.valid and gear_tip.rarity==item.rarity
     assert [str(x.value_text) for x in gear_tip.affix_entries]==[str(x.value_text) for x in tip.affix_entries]
     assert ok(owner.unequip_to_inventory(slot,item.instance_id))
     assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
     assert next(e for e in eq.get_snapshot().items if e.instance_id.to_string()==identifier).instance.export_text()==payload
     assert ok(owner.unequip_to_inventory(slot,item.instance_id))
     state['cases'][quality]={'definition':definition.get_path_name(),'source_rarity':definition.source_rarity,'guid':identifier,'roll_count':len(item.rolled_affixes),'payload':payload,'pickup_equip_reequip_preserved':True,'tooltip_matches':True}
    if equipment_count==0:state['no_equipment_ground']+=1
    enemy.destroy_actor()
    if state['kills']%60==0:
     (out/'pie-progress.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if len(state['cases'])==6:
     u.GameplayStatics.get_player_controller(world,0).toggle_character_menu();state['stage']='capture';state['stamp']=time.monotonic();return
   return
  if state['stage']=='capture' and time.monotonic()-state['stamp']>2:
   for case in state['cases'].values():
    current=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==case['guid'])
    assert current.instance.export_text()==case['payload']
   state['menu_open_preserves_payloads']=True
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'six-qualities.png').as_posix()+'" -nosuffix')
   state['stage']='finish';state['stamp']=time.monotonic();return
  if state['stage']=='finish' and time.monotonic()-state['stamp']>2:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
