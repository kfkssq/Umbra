"""Check the selected Phoenix icon in HUD and skill tree without saving gameplay assets."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SkillMatte';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
expected='/Game/Asset/Icons/flat_skills_icons_no_color/warrior/warrior_29.warrior_29'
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
   slot=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.slot_index==5)
   all_slots=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False)
   for cell in all_slots:
    glass=lib.find_presentation_widget(cell,'W_Item_Slot.Button_0')
    assert glass.get_visibility()==u.SlateVisibility.HIDDEN,str(cell.slot_index)
   report['checks'].append('Glass overlay hidden in all '+str(len(all_slots))+' HUD slots')
   view=slot.read_view_state()
   assert view.icon.get_path_name()==expected and str(view.name)=='战意'
   report['checks'].append('HUD skill 6 uses warrior_29 and Battle Focus name')
   shot('hud');stamp=time.monotonic();stage='open';return
  if stage=='open' and time.monotonic()-stamp>2:
   pc=u.GameplayStatics.get_player_controller(world,0);pc.toggle_character_menu()
   menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
   menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView');tree.select_node(5,0)
   stage='tree';stamp=time.monotonic();return
  if stage=='tree' and time.monotonic()-stamp>2:
   for name in ['SelectedSkillIcon','SkillNode_5_0Icon','SkillShortcut5Icon']:
    widget=lib.find_presentation_widget(tree,name)
    assert widget.get_editor_property('brush').get_editor_property('resource_object').get_path_name()==expected,name
    report['checks'].append(name+' uses selected icon')
   assert str(lib.find_presentation_widget(tree,'SelectedSkillName').get_text())=='战意'
   shot('tree');stamp=time.monotonic();stage='done';return
  if stage=='done' and time.monotonic()-stamp>2:
   report['result']='passed';level.editor_request_end_play();stage='cleanup'
 except Exception:
  report.update(result='failed',error=traceback.format_exc())
  if level.is_in_play_in_editor():level.editor_request_end_play()
  stage='cleanup'
callback=u.register_slate_post_tick_callback(tick)

