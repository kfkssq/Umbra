"""Author only adjustment controls; verify actual UI handlers and gameplay state in PIE."""
import unreal as u,time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'StatAdjustments';out.mkdir(exist_ok=True)
r={'checks':[]}
try:
 assert L.configure_stat_adjustment_ui()
except Exception:
 (out/'author-error.txt').write_text(traceback.format_exc(),encoding='utf8');u.SystemLibrary.quit_editor();raise
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
phase='boot';stamp=start=time.monotonic();busy=False
def check(ok,name):
 assert ok,name
 r['checks'].append(name)
def find(w,n):return L.find_presentation_widget(w,n)
def rows():return list(u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCombatStatEntry,False))
def row(s):return next(w for w in rows() if w.combat_stat==s)
def stage(n):
 global phase,stamp
 phase=n;stamp=time.monotonic()
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 r.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,pc,p,world,primary,progress,entry,points,value,tests,page,speed,health,crit,greystone_tests
 if busy:return
 busy=True
 try:
  assert time.monotonic()-start<170,phase
  if phase=='boot':level.editor_request_begin_play();stage('wait');return
  if phase in ['automation-start','automation-wait']:
   if phase=='automation-start':
    if level.is_in_play_in_editor():return
    u.SystemLibrary.execute_console_command(ed.get_editor_world(),'Automation RunTests Umbra.UI.StatAdjustments.Gameplay')
    stage('automation-wait');return
   if time.monotonic()-stamp>15:finish()
   return
  if time.monotonic()-stamp<(12 if phase=='wait' else 2):return
  if phase=='wait':
   world=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);p=u.GameplayStatics.get_player_pawn(world,0)
   L.prepare_skill_test(world);pc.remove_attribute_debug_panel();pc.toggle_character_menu();stage('primary');return
  if phase=='primary':
   primary=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterStatsPanel,False) if find(w,'PrimaryPointsText'))
   progress=pc.player_state.get_component_by_class(u.UmbraProgressionComponent)
   entry=find(primary,'StrengthEntry');points=progress.primary_points;value=str(find(entry,'StatValueText').get_text())
   check(not find(entry,'DeallocateButton').get_is_enabled(),'Cannot refund unallocated base points')
   find(entry,'AllocateButton').on_clicked.broadcast();stage('allocated');return
  if phase=='allocated':
   check(progress.primary_points==points-1 and str(find(entry,'StatValueText').get_text())!=value,'Plus changes live primary and spends one point')
   check(find(entry,'DeallocateButton').get_is_enabled(),'Minus enabled after allocation')
   find(entry,'DeallocateButton').on_clicked.broadcast();stage('refunded');return
  if phase=='refunded':
   check(progress.primary_points==points and str(find(entry,'StatValueText').get_text())==value,'Minus restores allocation and budget')
   shot('primary')
   page=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCombatInfo,False)[0]
   child=page;parent=child.get_parent()
   while parent:
    if isinstance(parent,u.WidgetSwitcher):parent.set_active_widget(child)
    child=parent;parent=child.get_parent()
   tests=pc.player_state.get_component_by_class(u.UmbraStatTestingComponent);check(tests is not None,'Per-character test component present')
   speed=p.character_movement.max_walk_speed
   find(row(u.UmbraCombatStat.MOVE_SPEED),'AllocateButton').on_clicked.broadcast()
   check(abs(p.character_movement.max_walk_speed-speed-25)<.01,'UI plus changes actual movement speed')
   crit=row(u.UmbraCombatStat.CRITICAL_DAMAGE).combat_value.value
   check('×' in str(row(u.UmbraCombatStat.CRITICAL_DAMAGE).combat_value.text),'Critical row displays multiplier')
   find(row(u.UmbraCombatStat.CRITICAL_DAMAGE),'AllocateButton').on_clicked.broadcast()
   check(row(u.UmbraCombatStat.CRITICAL_DAMAGE).combat_value.value>crit,'Critical test bonus updates multiplier')
   check(not find(row(u.UmbraCombatStat.BASE_WEAPON_DAMAGE),'AllocateButton').get_is_enabled(),'Derived weapon output disabled')
   tests.adjust(u.UmbraCombatStat.HEALTH_REGENERATION,2)
   L.set_skill_test_attribute(p,'Health',L.read_test_attribute(p,'MaxHealth')-20);health=L.read_test_attribute(p,'Health')
   stage('recovery');return
  if phase=='recovery':
   check(L.read_test_attribute(p,'Health')>health+1,'Regen adjustment restores actual health over time')
   shot('secondary-attack');stage('utility');return
  if phase=='utility':
   find(page,'AttackRows').set_visibility(u.SlateVisibility.COLLAPSED);find(page,'DefenseRows').set_visibility(u.SlateVisibility.COLLAPSED)
   shot('secondary-utility');stage('switch');return
  if phase=='switch':
   greystone_tests=tests;check(pc.switch_to_character(1),'Switch to Sparrow')
   stage('sparrow');return
  if phase=='sparrow':
   tests=pc.player_state.get_component_by_class(u.UmbraStatTestingComponent)
   check(tests!=greystone_tests and tests.get_adjustment(u.UmbraCombatStat.MOVE_SPEED)==0,'Test deltas do not leak across characters')
   check(pc.switch_to_character(0),'Return Greystone');stage('reset');return
  if phase=='reset':
   p=u.GameplayStatics.get_player_pawn(world,0)
   check(greystone_tests.get_adjustment(u.UmbraCombatStat.MOVE_SPEED)==25,'Returning character retains session test delta')
   find(page,'ResetStatTestsButton').on_clicked.broadcast()
   check(abs(p.character_movement.max_walk_speed-speed)<.01,'Reset restores actual movement speed')
   check(abs(row(u.UmbraCombatStat.CRITICAL_DAMAGE).combat_value.value-crit)<.001,'Reset restores critical reference')
   check(progress.primary_points==points,'Test reset does not touch primary point budget')
   level.editor_request_end_play();stage('automation-start');return
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
