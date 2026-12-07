"""PIE: full pile above ground, survives at distance, then automatically transfers after five seconds."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GoldDrop';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();state={'stage':0}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def gold():return sum(e.instance.quantity for e in player.player_state.get_inventory_component().get_snapshot().items if str(e.definition.definition_id)=='Currency.Gold')
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(handle)
def tick(dt):
 global world,player,coin,spawn_time,baseline
 try:
  assert time.monotonic()-start<180,state
  if state['stage']==0:level.editor_request_begin_play();state['stage']=1;return
  if state['stage']==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   baseline=gold();enemy=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0]
   enemy.set_actor_location(player.get_actor_location()+u.Vector(550,0,0),False,True)
   enemy.set_editor_properties(dict(enable_loot=False,gold_min=7,gold_max=7,experience_reward=0))
   assert u.UmbraEquipmentNetworkTestLibrary.kill_enemy_for_loot_test(enemy)
   coin=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)[0]
   # Keep the sizing screenshot clear of the corpse; only this PIE test moves the drop.
   clear=player.get_actor_location()+u.Vector(180,260,0)
   clear.z=coin.get_actor_location().z
   coin.set_actor_location(clear,False,True)
   assert abs(coin.get_editor_property('auto_collect_delay')-5)<.001
   spawn_time=u.GameplayStatics.get_time_seconds(world)
   state['distance']=player.get_actor_location().distance(coin.get_actor_location());assert state['distance']>300
   state['mesh']=coin.mesh.static_mesh.get_path_name();assert '/LOD0/' in state['mesh']
   state['stage']=2;return
  if state['stage']==5:
   if not level.is_in_play_in_editor():finish()
   return
  elapsed=u.GameplayStatics.get_time_seconds(world)-spawn_time
  if state['stage']==2:
   if .10<elapsed<.35 and 'airborne_height' not in state:
    origin,extent=coin.get_actor_bounds(False)
    state['airborne_height']=origin.z-extent.z-coin.get_actor_location().z
    assert state['airborne_height']>20,state
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
   if elapsed<2:return
   assert state.get('airborne_height',0)>20,state
   assert coin in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)
   assert gold()==baseline
   origin,extent=coin.get_actor_bounds(False)
   state['pile_width_cm']=max(extent.x,extent.y)*2
   state['base_clearance']=origin.z-extent.z-coin.get_actor_location().z
   assert abs(state['base_clearance'])<.2,state
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
   state['visible_at']=elapsed;state['stage']=3;return
  if state['stage']==3:
   if elapsed<4.5:return
   assert gold()==baseline
   state['uncollected_at']=elapsed;state['stage']=4;return
  if state['stage']==4:
   if elapsed<5.5:return
   assert gold()==baseline+7,(baseline,gold())
   assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)
   state['collected_at']=elapsed;state['gold_delta']=gold()-baseline
   level.editor_request_end_play();state['stage']=5;return
  if state['stage']==5 and not level.is_in_play_in_editor():finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
