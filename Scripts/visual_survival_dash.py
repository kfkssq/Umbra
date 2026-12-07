"""Slow-motion visual acceptance; saved skill tuning is never changed."""
import unreal as u,time,json,traceback
from pathlib import Path
out=(Path(u.Paths.project_saved_dir())/'SurvivalSkills/Visual').resolve();out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;V=u.UmbraSurvivalTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
began=time.monotonic();stage='warm';world=player=None;stamp=0;frames=[.035,.07,.12,.17,.3,.7];result={'frames':[]}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 result.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(result,indent=2),encoding='utf8')
 if world:u.GameplayStatics.set_global_time_dilation(world,1.)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,player,stamp
 try:
  assert time.monotonic()-began<150,'visual timeout'
  if stage=='warm':
   if time.monotonic()-began<25:return
   level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<36:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
   for enemy in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):enemy.destroy_actor()
   assert L.verify_survival_accessory_order(player).startswith('passed')
   for name in ['NS_Dash_Fire','NS_Blink_Fire']:V.inspect_niagara_sources(u.load_asset('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/'+name))
   player.set_actor_location(u.Vector(-2200,-2200,90),False,True)
   u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
   stamp=u.GameplayStatics.get_time_seconds(world);stage='settle';return
  now=u.GameplayStatics.get_time_seconds(world)
  if stage=='settle':
   if now-stamp<2:return
   u.GameplayStatics.set_global_time_dilation(world,.1)
   assert L.inject_skill_test_input(player,7,True)
   stamp=now;stage='dash';return
  elapsed=now-stamp
  L.inject_skill_test_input(player,7,elapsed<.1)
  if frames and elapsed>=frames[0]:
   at=frames.pop(0);filename=out/('fire-'+str(round(at*1000))+'.png')
   assert V.capture_survival_viewport(player,str(filename))
   active=[c.get_asset().get_name() for c in player.get_components_by_class(u.NiagaraComponent) if c.get_asset() and c.is_active()]
   result['frames'].append(dict(time=elapsed,active=active,file=str(filename)))
  if not frames:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
