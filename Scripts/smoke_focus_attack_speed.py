"""Save approved duration, then inspect actual focus buff and basic attack cadence without screenshots."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/globals().get('REVIEW_OUTPUT','FocusAttackSpeed');out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
report={'before_duration':d.focus_duration,'growth_enabled':d.use_school_buff_growth,'speed_growth':str(d.focus_attack_speed_growth),'samples':[]}
d.set_editor_property('focus_duration',15.)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
began=time.monotonic();stage='start';last_sample=-1
def finish(error=''):
 global closing,close_handle
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);closing=time.monotonic();close_handle=u.register_slate_post_tick_callback(close)
def close(dt):
 if level.is_in_play_in_editor() or time.monotonic()-closing<3:return
 u.unregister_slate_post_tick_callback(close_handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,player,target,stamp,last_sample,buff_start,baseline
 try:
  assert time.monotonic()-began<140,'timeout '+stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 60');u.SystemLibrary.execute_console_command(world,'umbra.Attack.Log 1')
   player.set_actor_location(u.Vector(3000,3000,100),False,True)
   target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(100,0,0),False,True)
   baseline=L.read_test_attribute(player,'AttackSpeed');report['baseline']=baseline
   if 'READ_HUD' in globals():report['hud_baseline']=READ_HUD(world)
   assert L.start_audio_test_attack(player,target)
   stamp=u.GameplayStatics.get_time_seconds(world);stage='baseline';return
  now=u.GameplayStatics.get_time_seconds(world)
  if stage=='baseline' and now-stamp<=6:L.start_audio_test_attack(player,target)
  if stage=='baseline' and now-stamp>6:
   L.interrupt_skill_test(player,False)
   assert L.inject_skill_test_input(player,5)
   stamp=now;stage='buff';return
  if stage=='buff':
   if now-stamp<1.5:return
   speed=L.read_test_attribute(player,'AttackSpeed');report['buff_speed']=speed
   buff_start=now;assert L.start_audio_test_attack(player,target);stage='monitor'
  if stage=='monitor':
   L.start_audio_test_attack(player,target)
   age=now-stamp;speed=L.read_test_attribute(player,'AttackSpeed')
   if int(age)!=last_sample:
    last_sample=int(age);report['samples'].append(dict(age=age,speed=speed,visuals=len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual))))
    if 'READ_HUD' in globals():report['samples'][-1]['hud']=READ_HUD(world)
   if age>17:
    assert abs(speed-baseline)<.001,'speed not restored'
    assert report['buff_speed']>baseline+.001,'focus did not increase actual GAS attack speed'
    finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
