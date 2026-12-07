import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SlotIconIntegration'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=time.monotonic();stage=0

def tick(dt):
 global stage
 try:
  assert time.monotonic()-start<100
  if stage==0:level.editor_request_begin_play();stage=1
  elif stage==1 and level.is_in_play_in_editor() and time.monotonic()-start>12:
   world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
   pc=u.GameplayStatics.get_player_controller(world,0);pc.toggle_character_menu();stage=2
  elif stage==2 and time.monotonic()-start>16:
   rows=[]
   for w in u.ObjectIterator(u.UmbraEquipmentSlotWidget):
    if not w.get_owning_player():continue
    kind=w.get_slot_type()
    expected={'MAIN_HAND':'T_EmptyMainHand','OFF_HAND':'T_EmptyOffHand','AMULET':'T_EmptyRelic','AMULET2':'T_EmptyRelic','RING1':'T_EmptyRelic','RING2':'T_EmptyRelic'}
    key=next((k for k in expected if kind==getattr(u.UmbraEquipmentSlot,k)),None)
    if not key:continue
    img=u.UmbraSkillEditorLibrary.find_presentation_widget(w,'EmptyIcon')
    assert img and img.get_editor_property('brush').resource_object.get_name()==expected[key]
    if not w.has_item():assert img.get_visibility()==u.SlateVisibility.HIT_TEST_INVISIBLE
    rows.append(key)
   assert len(rows)>=6,rows
   (out/'pie.json').write_text(json.dumps(dict(result='passed',slots=rows)))
   finish()
 except Exception:
  (out/'pie.json').write_text(json.dumps(dict(result='failed',error=traceback.format_exc())))
  finish()
def finish():
 level.editor_request_end_play();u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
