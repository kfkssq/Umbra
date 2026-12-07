"""Capture real movement with constant health/resource; no asset or gameplay saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'VitalsMovement';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'samples':[]};began=time.monotonic();stage='start';world=player=None;last=-1
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if player:L.inject_movement_test_input(player,u.Vector2D())
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,player,bars,stamp,last,start
 try:
  assert time.monotonic()-began<110,stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world)
   for n,v in [('HealthRegen',0),('ResourceRegen',0),('Health',400),('Resource',40)]:assert L.set_skill_test_attribute(player,n,v)
   bars=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraPlayerAttributeBar,False) if w.get_class().get_name() in ['WBP_PlayerHealthBar_C','WBP_PlayerResourceBar_C']]
   assert len(bars)==2
   start=player.get_actor_location();stamp=u.GameplayStatics.get_time_seconds(world);stage='move';return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  if elapsed>10:
   report['displacement']=(player.get_actor_location()-start).length()
   assert report['displacement']>100,'Actor did not move'
   finish();return
  assert L.inject_movement_test_input(player,u.Vector2D(0.4 if elapsed<5 else -0.4,1.))
  index=int(elapsed*2)
  if index==last:return
  last=index;sample={'time':elapsed,'bars':[]}
  for bar in bars:
   text=L.find_presentation_widget(bar,'ValueText')
   entry={'class':bar.get_class().get_name(),'text':str(text.get_text()),'visibility':str(text.get_visibility()),'opacity':text.get_render_opacity(),'bar_visibility':str(bar.get_visibility())}
   assert entry['text'] and entry['opacity']==0.,'Native foreground owns visible number rendering'
   sample['bars'].append(entry)
  report['samples'].append(sample)
  u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('frame-'+str(index)+'.png')).as_posix()+'" -nosuffix')
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)

