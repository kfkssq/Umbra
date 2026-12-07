"""Rendered PIE school UI fixture: transient equipment, real school resolver and WBP."""
import unreal as u
import time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
out=Path(u.Paths.project_saved_dir()).resolve()/'SchoolUI';out.mkdir(exist_ok=True)
state={'stage':'start','colors':[]};began=time.monotonic();stamp=0
world=player=tip=slot=icon=frame=None
index=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(name):
 global stamp
 state['stage']=name;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(callback)
 u.EditorPythonScripting.set_keep_python_script_alive(False)
 u.SystemLibrary.quit_editor()
def color(c):return [round(c.r,5),round(c.g,5),round(c.b,5),round(c.a,5)]
def tick(dt):
 global world,player,tip,slot,icon,frame,index
 try:
  assert time.monotonic()-began<120,state
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world)
   slots=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False)
   slot=next(w for w in slots if w.slot_index==0)
   equipment=player.player_state.get_equipment_component()
   rules=equipment.get_editor_property('school_rules')
   assert rules and len(rules.references)==6,'Saved prototype binding missing'
   state['rules']=rules.get_path_name()
   fire=u.load_asset('/Game/Items/GeneratedEquipment/V2/Affixes/DA_Affix_FireA')
   assert all(t.values.damage_bonus.attack_source==u.UmbraBonusAttackSource.ANY for t in fire.tiers)
   equipment.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
   slot.refresh_skill()
   icon=L.find_presentation_widget(slot,slot.get_editor_property('icon_widget_path'))
   frame=L.find_presentation_widget(slot,slot.get_editor_property('frame_widget_path'))
   state['original_icon']=color(icon.get_editor_property('color_and_opacity'))
   state['original_frame']=frame.get_editor_property('background').export_text()
   for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraAttributeDebugPanel,False):w.set_visibility(u.SlateVisibility.COLLAPSED)
   stage('equip');return
  if state['stage']=='equip':
   if tip:tip.remove_from_parent()
   tip=L.show_school_ui_test(player,index);assert tip,'Fixture failed'
   stage('check');return
  if state['stage']=='check':
   if time.monotonic()-stamp<1:return
   view=slot.read_view_state();data=tip.get_tooltip_data()
   assert view.school.has_school and view.school.element==data.school.element
   text=L.find_presentation_widget(tip,'SchoolText')
   item_type=L.find_presentation_widget(tip,'ItemTypeText')
   assert text.font.export_text()==item_type.font.export_text()
   assert text.get_visibility()!=u.SlateVisibility.COLLAPSED
   tint=color(icon.get_editor_property('color_and_opacity'))
   assert tint==color(text.color_and_opacity.specified_color),(tint,str(text.color_and_opacity))
   assert frame.get_editor_property('background').export_text()==state['original_frame'],'Profession border changed'
   state['colors'].append(dict(element=str(data.school.element),text=str(text.get_text()),color=tint))
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
   stage('capture');return
  if state['stage']=='capture':
   if time.monotonic()-stamp<1:return
   index+=1
   if index<6:stage('equip');return
   player.player_state.get_equipment_component().unequip(u.UmbraEquipmentSlot.MAIN_HAND)
   tip.clear_tooltip_data();stage('clear');return
  if state['stage']=='clear':
   if time.monotonic()-stamp<1:return
   assert not slot.read_view_state().school.has_school
   assert color(icon.get_editor_property('color_and_opacity'))==state['original_icon']
   assert L.find_presentation_widget(tip,'SchoolText').get_visibility()==u.SlateVisibility.COLLAPSED
   state['unequip_restored']=True
   finish()
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)


