"""Rendered PIE: actual normal and guaranteed-critical primary attacks; no asset saves."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DamageAudio';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',cases=[]);began=time.monotonic();world=player=target=None;stamp=0;case=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,stamp,case
 try:
  assert time.monotonic()-began<150,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');state['stage']='next'
  now=u.GameplayStatics.get_time_seconds(world)
  if state['stage']=='next':
   if len(state['cases'])==2:finish();return
   critical=bool(state['cases']);target=L.prepare_skill_test(world)
   target.set_actor_location(player.get_actor_location()+u.Vector(0,100,0),False,True)
   L.set_skill_test_attribute(player,'CriticalChance',1 if critical else 0)
   L.set_skill_test_attribute(player,'Health',100);L.set_skill_test_attribute(player,'HealthRegen',0)
   case=dict(critical=critical,start=now,hp_before=L.read_test_attribute(target,'Health'),attacks=0)
   state['cases'].append(case);stamp=now;state['stage']='run';return
  t=now-stamp
  if t<6 and int(t/1.1)>=case['attacks']:
   assert L.start_audio_test_attack(player,target);case['attacks']+=1
  if t>7:
   case.update(end=now,hp_after=L.read_test_attribute(target,'Health'))
   assert case['hp_after']<case['hp_before'],'no damage'
   state['stage']='next'
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
