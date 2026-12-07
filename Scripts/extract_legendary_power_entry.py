"""Extract the approved power row and preview only this presentation change."""
import unreal as u,time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterMenuPolishV4'
out.mkdir(exist_ok=True)
assert L.extract_legendary_power_entry()
def widgets(path):return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(u.load_asset(path))}
p=widgets('/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute')
e=widgets('/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry')
assert 'LegendaryPowerEntry' in p and 'LegendaryPreviewCard' not in p
assert e['LegendaryPreviewName'].get_parent()==e['LegendaryPreviewIcon'].get_parent().get_parent()
r={'checks':['Independent entry replaces parent card','Power icon and name remain in one row'],'outer_padding':str(p['LegendaryPowerEntry'].slot.padding),'inner_padding':str(e['PowerFrame'].padding)}
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
phase='boot';stamp=began=time.monotonic();busy=False
def stage(name):
 global phase,stamp
 phase=name;stamp=time.monotonic()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 r.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,world,pc
 if busy:return
 busy=True
 try:
  assert time.monotonic()-began<110,phase
  if phase=='boot':level.editor_request_begin_play();stage('wait');return
  if time.monotonic()-stamp<(12 if phase=='wait' else 2):return
  if phase=='wait':
   world=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   L.prepare_skill_test(world);pc.remove_attribute_debug_panel();pc.toggle_character_menu();stage('menu');return
  if phase=='menu':
   panel=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterStatsPanel,False) if L.find_presentation_widget(w,'LegendaryPowerEntry'))
   assert L.find_presentation_widget(panel,'LegendaryPowerEntry.PowerFrame')
   assert '测试' in str(L.find_presentation_widget(panel,'LegendaryPowerEntry.LegendaryPreviewName').get_text())
   r['checks'].append('Nested power entry renders in live menu')
   shot('greystone-menu');stage('switch');return
  if phase=='switch':
   assert pc.switch_to_character(1)
   r['checks'].append('Character switch succeeds with independent entry');stage('sparrow');return
  if phase=='sparrow':shot('sparrow-menu');stage('done');return
  if phase=='done':finish()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
