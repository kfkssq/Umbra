"""Rendered PIE: violet dynamic XP material tracks authoritative progression."""
import unreal as u
import time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
out=Path(u.Paths.project_saved_dir()).resolve()/'ExperienceBarRestore';out.mkdir(exist_ok=True)
start=stamp=time.monotonic();state={'stage':'start','samples':[]}
world=player=control=p=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False)
 u.log('EXPERIENCE_RESTORE_PIE_'+state['result'].upper())
 u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,control,p,stamp
 try:
  assert time.monotonic()-start<120,state
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and time.monotonic()-start>15 and level.is_in_play_in_editor():
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   p=player.player_state.get_progression_component()
   widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,False)
   hud=next(w for w in widgets if w.get_class().get_name()=='WBP_PlayerExperienceBar_C')
   control=L.find_presentation_widget(hud,'W_ProgressBar_Red')
   assert control.get_class().get_name()=='W_ProgressBar_Red_C'
   mat=control.get_editor_property('ProgressBarMaterial')
   assert mat.get_editor_property('parent').get_name()=='Mat_GUI_ProgressBar_Violet'
   assert control.get_editor_property('DynamicMaterial')
   assert str(L.find_presentation_widget(hud,'ValueText').get_text())==''
   state['stage']='initial';stamp=time.monotonic();return
  if state['stage'] in ['initial','partial','upgraded'] and time.monotonic()-stamp>2:
   required=p.get_required_experience();expected=p.experience/required if required else 1
   actual=control.get_editor_property('DynamicMaterial').get_scalar_parameter_value('Value')
   assert abs(actual-expected)<.001,(actual,expected)
   state['samples'].append(dict(stage=state['stage'],level=p.level,actual=actual,expected=expected))
   if state['stage']=='upgraded':
    assert p.level>state['initial_level']
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
    state['stage']='capture';stamp=time.monotonic();return
   if state['stage']=='initial':
    state['initial_level']=p.level;assert p.grant_experience(max(1,required//4));state['stage']='partial'
   else:
    assert p.grant_experience(required-p.experience+10);state['stage']='upgraded'
   stamp=time.monotonic()
  if state['stage']=='capture' and time.monotonic()-stamp>3:finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
