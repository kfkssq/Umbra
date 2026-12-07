"""Real material pickup and gold collection must dispatch different saved audio rows."""
import unreal as u,time,json,traceback,runpy
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();runpy.run_path(str(root/'Scripts/configure_gold_pickup_audio.py'))
out=root/'Saved/GoldAudio';level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();state={'stage':0};stamp=start
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle)
def tick(dt):
 global world,pc,player,stamp,identity
 try:
  assert time.monotonic()-start<120,state
  if state['stage']==0:level.editor_request_begin_play();state['stage']=1;return
  if state['stage']==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);player=pc.get_controlled_pawn()
   u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
   source=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0]
   table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
   category=next(c for c in table.categories if c.category==u.UmbraItemCategory.MATERIAL)
   global targeted,spawned
   targeted=u.new_object(u.UmbraLootTable)
   targeted.set_editor_properties(dict(use_type_groups=True,categories=[category]))
   spawned=u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(source)
   spawned.set_editor_properties(dict(enable_loot=True,loot_table=targeted,loot_item_level=1,gold_min=0,gold_max=0,experience_reward=0))
   assert u.UmbraEquipmentNetworkTestLibrary.kill_enemy_for_loot_test(spawned)
   stamp=time.monotonic();state['stage']=10;return
  if state['stage']==10:
   if time.monotonic()-stamp<2:return
   drops=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem)
   material=next(d for d in drops if d.get_item_instance().definition.item_category==u.UmbraItemCategory.MATERIAL)
   identity=material.get_item_instance().instance_id
   state['quantity']=material.get_item_instance().quantity
   state['material']=str(material.get_item_instance().definition.definition_id)
   state['before_material']=sum(e.instance.quantity for e in pc.player_state.get_inventory_component().get_snapshot().items if str(e.definition.definition_id)==state['material'])
   player.set_actor_location(material.get_actor_location()+u.Vector(0,0,80),False,True)
   pc.call_method('ServerPickupWorldItem',(material,))
   stamp=time.monotonic();state['stage']=2;return
  if state['stage']==2:
   if time.monotonic()-stamp<1:return
   state['after_material']=sum(e.instance.quantity for e in pc.player_state.get_inventory_component().get_snapshot().items if str(e.definition.definition_id)==state['material'])
   assert state['after_material']==state['before_material']+state['quantity']
   enemy=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0]
   enemy.set_editor_properties(dict(enable_loot=False,gold_min=7,gold_max=7,experience_reward=0))
   assert u.UmbraEquipmentNetworkTestLibrary.kill_enemy_for_loot_test(enemy)
   stamp=time.monotonic();state['stage']=3;return
  if state['stage']==3:
   if time.monotonic()-stamp<1:return
   coins=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)
   if coins:player.set_actor_location(coins[0].get_actor_location()+u.Vector(0,0,80),False,True)
   else:
    # A nearby death can already auto-collect before this callback; verify the transfer next.
    state['collected_before_approach']=True
   stamp=time.monotonic();state['stage']=4;return
  if state['stage']==4:
   if time.monotonic()-stamp<2:return
   state['gold']=sum(e.instance.quantity for e in pc.player_state.get_inventory_component().get_snapshot().items if str(e.definition.definition_id)=='Currency.Gold')
   assert state['gold']==7
   level.editor_request_end_play();stamp=time.monotonic();state['stage']=5;return
  if state['stage']==5 and not level.is_in_play_in_editor() and time.monotonic()-stamp>2:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
