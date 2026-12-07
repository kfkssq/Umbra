"""Rendered PIE: actual slot4, expiry and GAS damage depletion, one dissipation each."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'GuardAudio'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_Guard');sound=d.end_sound
assert sound==d.shield_break_sound and not sound.get_editor_property('looping')
assert sound.get_path_name().startswith('/Game/Asset/DownloadedAudio/SFXMintMagicDebuff/')
state=dict(stage='start',cases=[]);began=time.monotonic();world=player=None;cd=0;pending=['expiry','depletion'];case=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'end-pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,case,cd
 try:
  assert time.monotonic()-began<120,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');state['stage']='next';return
  if state['stage']=='next':
   if not pending:finish();return
   target=lib.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,2000,0),False,True)
   case=dict(name=pending.pop(0),start=u.GameplayStatics.get_time_seconds(world),samples=[]);state['cases'].append(case);state['stage']='run';return
  if state['stage']!='run':return
  t=u.GameplayStatics.get_time_seconds(world)-case['start'];lib.inject_skill_test_input(player,3,t<.08)
  if case['name']=='depletion' and t>1 and not case.get('damaged'):
   shield=lib.read_test_attribute(player,'Shield');assert shield>0
   assert lib.apply_skill_audio_test_damage(player,shield);case['damaged']=True
  n=lib.count_skill_test_sound(player,sound);shield=lib.read_test_attribute(player,'Shield');case['samples'].append(dict(t=t,sound=n,shield=shield))
  if t<d.guard_duration+2.5:return
  rows=case['samples'];audio=[s for s in rows if s['sound']];assert audio,'missing dissipation'
  assert any(s['shield']>0 for s in rows),'no shield created'
  assert all(s['shield']==0 for s in audio),'sound before shield disappears'
  starts=sum(s['sound']>0 and (i==0 or rows[i-1]['sound']==0) for i,s in enumerate(rows));assert starts==1 and max(s['sound'] for s in rows)==1,'duplicate sound'
  assert not rows[-1]['sound'] and not rows[-1]['shield'],'leak'
  assert abs(audio[0]['t']-(d.guard_duration if case['name']=='expiry' else 1))<.2,'incorrect disappearance timing'
  case.update(result='passed',starts=starts,sound_start=audio[0]['t'],sound_end=audio[-1]['t']);state['stage']='next'
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
