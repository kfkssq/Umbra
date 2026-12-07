"""Actual slot 4 PIE input: shield and activation sound begin together, play once, expire."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'GuardAudio'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_Guard');sound=d.cast_sound
assert sound.get_path_name().startswith('/Game/Asset/DownloadedAudio/RyusaMagicShield/') and not sound.get_editor_property('looping')
state=dict(stage='start',samples=[]);began=time.monotonic();world=player=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player
 try:
  assert time.monotonic()-began<100,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   target=lib.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,2000,0),False,True)
   state.update(stage='run',start=u.GameplayStatics.get_time_seconds(world));return
  if state['stage']!='run':return
  t=u.GameplayStatics.get_time_seconds(world)-state['start']
  lib.inject_skill_test_input(player,3,t<.08)
  n=lib.count_skill_test_sound(player,sound);shield=lib.read_test_attribute(player,'Shield')
  state['samples'].append(dict(t=t,sound=n,shield=shield))
  if t<d.guard_duration+2:return
  rows=state['samples'];audio=[s for s in rows if s['sound']];active=[s for s in rows if s['shield']>0]
  assert audio and active,'missing sound or shield'
  assert abs(audio[0]['t']-active[0]['t'])<.1,'sound not aligned with shield creation'
  assert max(s['sound'] for s in rows)==1,'duplicate activation sounds'
  starts=sum(s['sound']>0 and (i==0 or rows[i-1]['sound']==0) for i,s in enumerate(rows));assert starts==1,'repeated activation'
  assert not rows[-1]['sound'] and not rows[-1]['shield'],'expiry leaked sound/shield'
  state.update(sound_start=audio[0]['t'],shield_start=active[0]['t'],sound_end=audio[-1]['t'],starts=starts)
  finish()
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
