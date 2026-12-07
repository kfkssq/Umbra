"""Real-RHI PIE: inspect both rigs, render UI, verify animation and menu lifecycle."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RoguePreviewRepair';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();stage=0;stamp=start;report={'checks':[]};first={}
def check(ok,label):
 assert ok,label
 report['checks'].append(label)
def rigs():return list(u.GameplayStatics.get_all_actors_of_class(editor.get_game_world(),u.UmbraPresentationActor))
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 level.editor_request_end_play();u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,stamp,first,pc
 try:
  assert time.monotonic()-start<140,'timeout'
  if stage==0:level.editor_request_begin_play();stage=1;return
  if stage==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<20:return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   pc.show_combat_hud();pc.toggle_character_menu()
   menu=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False)[0];menu.show_character_page()
   stamp=time.monotonic();stage=2;return
  if time.monotonic()-stamp<3:return
  if stage==2:
   check(len(rigs())==2,'independent portrait and full-body rigs')
   for a in rigs():
    m=a.portrait_mesh
    check('Sparrow' in m.get_skeletal_mesh_asset().get_path_name(),'Sparrow mesh '+a.get_name())
    check('ParagonSparrow' in m.animation_data.anim_to_play.get_path_name(),'Sparrow idle '+a.get_name())
    check(a.get_component_by_class(u.UmbraCharacterPreviewComponent).is_preview_active(),'active '+a.get_name())
    first[a.get_name()]=str(m.get_socket_transform('hand_l',u.RelativeTransformSpace.RTS_COMPONENT))
   u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/'character-menu.png').as_posix()+'" -nosuffix')
   stamp=time.monotonic();stage=3;return
  if stage==3:
   for a in rigs():
    check(first[a.get_name()]!=str(a.portrait_mesh.get_socket_transform('hand_l',u.RelativeTransformSpace.RTS_COMPONENT)),'animated '+a.get_name())
   pc.toggle_character_menu();stamp=time.monotonic();stage=4;return
  if stage==4:
   check(len(rigs())==1,'closing equipment releases full body only')
   pc.toggle_character_menu();stamp=time.monotonic();stage=5;return
  if stage==5:
   check(len(rigs())==2,'reopen recreates full body')
   u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/'reopened.png').as_posix()+'" -nosuffix')
   stamp=time.monotonic();stage=6;return
  if stage==6:finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
