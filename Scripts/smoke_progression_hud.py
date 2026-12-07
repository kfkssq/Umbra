"""PIE acceptance: unlabeled thin XP strip and independently updating portrait badge."""
import unreal as u
from pathlib import Path
import time,json,traceback
out=Path(u.Paths.project_saved_dir())/'ProgressionHUD';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();state={'stage':0};stamp=start
u.EditorPythonScripting.set_keep_python_script_alive(True)
find=u.UmbraSkillEditorLibrary.find_presentation_widget

def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 # Leave the editor available for review; Python-plugin shutdown is unstable on this host.
 u.unregister_slate_post_tick_callback(handle)

def inspect(expected,fill):
 widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraProgressionBar,False)
 xp=next(w for w in widgets if w.get_class().get_name()=='WBP_PlayerExperienceBar_C')
 badge=next(w for w in widgets if w.get_class().get_name()=='WBP_PlayerLevelBadge_C')
 assert str(find(xp,'ValueText').get_text())==''
 assert find(xp,'ValueText').get_visibility()==u.SlateVisibility.COLLAPSED
 assert abs(find(xp,'SizeBox_0').get_editor_property('height_override')-14)<.001
 text=str(find(badge,'LevelText').get_text());assert text==str(expected),text
 progress=find(xp,'W_ProgressBar_Red');actual=progress.get_editor_property('percent')
 assert abs(actual-fill)<.001,actual
 return dict(level=text,fill=actual)

def tick(dt):
 global world,p,stamp
 try:
  assert time.monotonic()-start<120
  if state['stage']==0:level.editor_request_begin_play();state['stage']=1;return
  if state['stage']==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   p=player.player_state.get_progression_component();state['initial']=inspect(1,0)
   assert p.grant_experience(145);stamp=time.monotonic();state['stage']=2;return
  if state['stage']==2:
   if time.monotonic()-stamp<7:return
   state['upgraded']=inspect(2,.3)
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI');stamp=time.monotonic();state['stage']=3;return
  if state['stage']==3 and time.monotonic()-stamp>2:
   level.editor_request_end_play();state['stage']=4;stamp=time.monotonic();return
  if state['stage']==4 and not level.is_in_play_in_editor() and time.monotonic()-stamp>2:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
