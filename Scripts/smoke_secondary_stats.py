"""Rendered PIE: existing combat menu, live secondary rows and lucky-hit utility entry."""
import unreal as u
import time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
out=Path(u.Paths.project_saved_dir()).resolve()/'SecondaryStats';out.mkdir(exist_ok=True)
state={'stage':'start'};began=time.monotonic();stamp=0
world=player=page=lucky=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,page,lucky
 try:
  assert time.monotonic()-began<100,state
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world)
   u.GameplayStatics.get_player_controller(world,0).toggle_character_menu()
   stage('menu');return
  if state['stage']=='menu':
   if time.monotonic()-stamp<1:return
   pages=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCombatInfo,False);assert pages,'Missing actual combat menu'
   page=pages[0]
   child=page;parent=child.get_parent()
   while parent:
    if isinstance(parent,u.WidgetSwitcher):parent.set_active_widget(child)
    child=parent;parent=child.get_parent()
   for name in ['AttackRows','DefenseRows']:L.find_presentation_widget(page,name).set_visibility(u.SlateVisibility.COLLAPSED)
   L.find_presentation_widget(page,'UtilityRows').set_visibility(u.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
   lucky=L.find_presentation_widget(page,'LuckyHitChance');assert lucky
   assert lucky.get_parent().get_name()=='UtilityRows'
   for name,val in [('LuckyHitChance',.06),('HealthRegen',3),('ResourceRegen',4),('AbilityHaste',25),('HealingBonus',.05),('ShieldGeneration',.06)]:assert L.set_skill_test_attribute(player,name,val)
   stage('check');return
  if state['stage']=='check':
   if time.monotonic()-stamp<1:return
   value=lucky.get_editor_property('combat_value');assert value.status==u.UmbraCombatStatStatus.LIVE
   assert abs(value.value-.06)<.0001 and '%' in str(value.text)
   state['lucky']=str(value.text);state['rows']={}
   for name in ['HealthRegeneration','ResourceRegeneration','AbilityHaste','HealingBonus','ShieldGeneration']:
    row=L.find_presentation_widget(page,name)
    if row:
     v=row.get_editor_property('combat_value');assert v.status==u.UmbraCombatStatStatus.LIVE
     state['rows'][name]=str(v.text)
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI');stage('capture');return
  if state['stage']=='capture':
   if time.monotonic()-stamp<2:return
   assert L.set_skill_test_attribute(player,'LuckyHitChance',.12);stage('update');return
  if state['stage']=='update':
   if time.monotonic()-stamp<1:return
   assert abs(lucky.get_editor_property('combat_value').value-.12)<.0001
   state['live_update']=True;finish()
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
