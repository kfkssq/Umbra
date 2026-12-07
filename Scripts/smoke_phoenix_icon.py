"""Check the selected Phoenix icon in HUD and skill tree without saving gameplay assets."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'PhoenixIcon';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
expected='/Game/UI/Icons/Greystone/T_PhoenixDive_Selected.T_PhoenixDive_Selected'
stage='start';started=stamp=time.monotonic();report={'checks':[]}
world=tree=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def shot(name):
 u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def tick(dt):
 global stage,stamp,world,tree
 try:
  if stage=='cleanup':
   if level.is_in_play_in_editor():return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
   (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
   u.unregister_slate_post_tick_callback(callback);return
  assert time.monotonic()-started<120,'timeout '+stage
  if stage=='start':
   level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<18:return
   world=editor.get_game_world()
   slot=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.slot_index==4)
   view=slot.read_view_state()
   assert view.icon.get_path_name()==expected and str(view.name)=='凤凰俯冲'
   report['checks'].append('HUD skill 5 uses selected icon and Phoenix name')
   shot('hud');stamp=time.monotonic();stage='open';return
  if stage=='open' and time.monotonic()-stamp>2:
   pc=u.GameplayStatics.get_player_controller(world,0);pc.toggle_character_menu()
   menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
   menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView');tree.select_node(4,0)
   stage='tree';stamp=time.monotonic();return
  if stage=='tree' and time.monotonic()-stamp>2:
   for name in ['SelectedSkillIcon','SkillNode_4_0Icon','SkillShortcut4Icon']:
    widget=lib.find_presentation_widget(tree,name)
    assert widget.get_editor_property('brush').get_editor_property('resource_object').get_path_name()==expected,name
    report['checks'].append(name+' uses selected icon')
   assert str(lib.find_presentation_widget(tree,'SelectedSkillName').get_text())=='凤凰俯冲'
   shot('tree');stamp=time.monotonic();stage='done';return
  if stage=='done' and time.monotonic()-stamp>2:
   report['result']='passed';level.editor_request_end_play();stage='cleanup'
 except Exception:
  report.update(result='failed',error=traceback.format_exc())
  if level.is_in_play_in_editor():level.editor_request_end_play()
  stage='cleanup'
callback=u.register_slate_post_tick_callback(tick)
