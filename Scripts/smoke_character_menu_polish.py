"""PIE menu/slot regression. Test points/resource changes are runtime fixtures only."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterMenuPolish'
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'checks':[]};phase='boot';stamp=began=time.monotonic();busy=False;frame=0
def check(ok,label):
 assert ok,label
 r['checks'].append(label)
def stage(name):
 global phase,stamp
 phase=name;stamp=time.monotonic()
def find(w,name):
 result=L.find_presentation_widget(w,name)
 if result is None and name.startswith('LegendaryPreview'):
  result=L.find_presentation_widget(w,'LegendaryPowerEntry.'+name)
 return result
def allwidgets(cls):return list(u.WidgetLibrary.get_all_widgets_of_class(world,cls,False))
def shot(name):
 u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 r.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,world,pc,p,menu,primary,progress,slots,points_before,value_before,frame,cd_before
 if busy:return
 busy=True
 try:
  assert time.monotonic()-began<170,phase
  if phase=='boot':level.editor_request_begin_play();stage('wait');return
  if phase=='dash-hold':
   held=time.monotonic()-stamp<.15
   L.inject_skill_test_input(p,7,held)
   if not held:stage('dash')
   return
  if time.monotonic()-stamp<(12 if phase=='wait' else 1.5):return
  if phase=='wait':
   world=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);p=u.GameplayStatics.get_player_pawn(world,0)
   L.prepare_skill_test(world);pc.remove_attribute_debug_panel();pc.toggle_character_menu();stage('menu');return
  if phase=='menu':
   menu=next(w for w in allwidgets(u.UmbraCharacterMenu) if w.is_in_viewport())
   hero=next(w for w in allwidgets(u.UmbraHeroInfo) if 'Forge' not in w.get_class().get_name())
   check(find(hero,'CharacterExperienceBar') is None,'Character menu XP bar removed')
   check('经验' in str(find(hero,'CharacterExperienceText').get_text()),'XP text retained')
   primary=next(w for w in allwidgets(u.UmbraCharacterStatsPanel) if find(w,'PrimaryPointsText'))
   check(find(primary,'CharacterStatusHeading') is not None,'Character status category exists')
   check('测试' in str(find(primary,'LegendaryPreviewName').get_text()),'Placeholder clearly marked test')
   check(find(primary,'PrimaryPointsText').get_parent().get_name()=='PrimaryPointsValue','Underlined points value bound')
   progress=pc.player_state.get_component_by_class(u.UmbraProgressionComponent)
   progress.set_editor_property('primary_points',5);progress.on_progression_changed.broadcast()
   points_before=progress.primary_points
   entry=find(primary,'StrengthEntry');value_before=str(find(entry,'StatValueText').get_text())
   button=find(entry,'AllocateButton');check(button.get_is_enabled(),'Allocate enabled with points')
   button.on_clicked.broadcast();stage('allocated');return
  if phase=='allocated':
   check(progress.primary_points==points_before-1,'Allocation spends exactly one point')
   check(str(find(primary,'PrimaryPointsText').get_text())=='4','Points badge refreshes')
   check(str(find(find(primary,'StrengthEntry'),'StatValueText').get_text())!=value_before,'Attribute value refreshes')
   shot('greystone-menu');stage('zero');return
  if phase=='zero':
   progress.set_editor_property('primary_points',0);progress.on_progression_changed.broadcast()
   check(not find(find(primary,'StrengthEntry'),'AllocateButton').get_is_enabled(),'Zero points disables plus')
   roots_before=[w.get_path_name() for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True)]
   check(pc.switch_to_character(1),'Switch to Sparrow')
   check(menu.is_in_viewport(),'Menu remains attached')
   check(roots_before==[w.get_path_name() for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True)],'No root UI recreation')
   p=u.GameplayStatics.get_player_pawn(world,0);stage('sparrow');return
  if phase=='sparrow':
   shot('sparrow-menu');stage('close-menu');return
  if phase=='close-menu':
   pc.toggle_character_menu()
   slots={w.slot_index:w for w in allwidgets(u.UmbraSkillSlotWidget) if w.get_parent()}
   check(slots[0].read_view_state().refined_frame and slots[1].read_view_state().refined_frame,'Sparrow uses shared frame renderer')
   check(slots[0].read_view_state().cooldown_remaining==0,'Core shooting has no fake cooldown')
   check(L.rogue_core_test_input(p,0),'Select rapid fire');stage('rapid');return
  if phase=='rapid':
   check(slots[0].read_view_state().effect_toggle,'Rapid fire ring stays enabled')
   check(not slots[1].read_view_state().effect_toggle,'Penetrating mode off')
   shot('rapid-active');check(L.rogue_core_test_input(p,1),'Select penetrating mode');stage('penetrating');return
  if phase=='penetrating':
   check(slots[1].read_view_state().effect_toggle and not slots[0].read_view_state().effect_toggle,'Mode rings mutually exclusive')
   check(L.set_skill_test_attribute(p,'Resource',0),'Empty resource fixture')
   check(L.set_skill_test_attribute(p,'ResourceRegen',0),'Stop fixture regeneration')
   stage('empty');return
  if phase=='empty':
   check(slots[1].read_view_state().effect_toggle and not slots[1].read_view_state().affordable,'Selected mode stays active when unaffordable')
   shot('selected-empty');check(L.rogue_core_test_input(p,1),'Turn selected mode off');stage('off');return
  if phase=='off':
   check(not slots[1].read_view_state().effect_toggle,'Ring cleared on toggle off')
   L.set_skill_test_attribute(p,'Resource',100)
   r['dash_configured_cd']=float(pc.player_state.initial_skill_slots[7].definition.cooldown_seconds)
   floor=L.spawn_skill_test_wall(p);floor.set_actor_scale3d(u.Vector(50,50,.1));floor.set_actor_location(u.Vector(5000,5000,-5),False,True)
   p.set_actor_location(u.Vector(5000,5000,90),False,True);stage('dash-ready');return
  if phase=='dash-ready':
   check(L.inject_skill_test_input(p,7),'Dash Enhanced Input accepted');stage('dash-hold');return
  if phase=='dash':
   L.inject_skill_test_input(p,7,False)
   check(slots[7].read_view_state().refined_frame,'Dash shares centered countdown renderer')
   cd_before=slots[7].read_view_state().cooldown_remaining
   check(cd_before>0 if r['dash_configured_cd']>0 else cd_before==0,'Dash HUD matches configured cooldown');shot('dash-cooldown');stage('cd');return
  if phase=='cd':
   check(slots[7].read_view_state().cooldown_remaining<cd_before if cd_before>0 else slots[7].read_view_state().cooldown_remaining==0,'Cooldown counts down or remains absent for zero-CD tuning')
   check(pc.switch_to_character(0),'Return Greystone')
   check(slots[0].read_view_state().refined_frame,'Warrior frame renderer preserved')
   pc.toggle_character_menu();stage('return');return
  if phase=='return':shot('greystone-return');stage('done');return
  if phase=='done':finish()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
