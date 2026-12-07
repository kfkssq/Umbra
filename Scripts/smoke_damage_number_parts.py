"""Rendered PIE: real wave hits; temporary formulas only, no asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'DamageNumberParts';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True)
started=stamp=time.monotonic();state={'stage':'start','cases':[]};seen=set();keep=[]
world=player=owner=target=None
cases=['Fire','Lightning','Cold','Radiant','Poison','Shadow','None']
cn=['fire','lightning','cold','radiant','poison','shadow']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(callback)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,owner,target,current,before
 try:
  assert time.monotonic()-started<150,state
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);owner=player.player_state
   target=L.prepare_skill_test(world);assert target
   for stat in ['Armor','MagicResistance','SlashingResistance','FireResistance','LightningResistance','ColdResistance','RadiantResistance','PoisonResistance','ShadowResistance','Shield','DodgeChance','BlockChance']:
    L.set_skill_test_attribute(target,stat,0.)
   L.set_skill_test_attribute(player,'CriticalChance',0.)
   wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');keep.append(wave)
   put(wave,base_hit_damage=put(wave.base_hit_damage,minimum=u.ScalableFloat(90.),maximum=u.ScalableFloat(90.),power_coefficient=u.ScalableFloat(0.)))
   enchanted={}
   for e in cases[:-1]:
    enchanted[getattr(u.UmbraWeaponDamageType,e.upper())]=put(u.UmbraSkillDamageFormula(),minimum=u.ScalableFloat(35.),maximum=u.ScalableFloat(35.),power_coefficient=u.ScalableFloat(0.))
   put(wave,enchantment_damage=enchanted)
   cdo=u.get_default_object(u.load_class(None,'/Game/UI/Combat/WBP_DamageNumber.WBP_DamageNumber_C'))
   put(cdo,hold_duration=2.)
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   L.inject_skill_test_input(player,0);stage('next');return
  if state['stage']=='next':
   if state.get('capture_pending') and time.monotonic()-stamp>.5:
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI');state['capture_pending']=False
   if time.monotonic()-stamp<3:return
   if not cases:finish();return
   current=cases.pop(0);eq=owner.get_equipment_component()
   for entry in list(eq.get_snapshot().items):owner.unequip_to_inventory(entry.slot,entry.instance_id)
   if current!='None':
    item=next(e.instance for e in owner.get_inventory_component().get_snapshot().items if str(e.instance.definition_id)=='StarterPreview.Sword'+current)
    assert owner.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,item.instance_id)==u.UmbraTransferResult.SUCCESS
   L.set_skill_test_attribute(player,'Resource',100.)
   target.set_actor_location(player.get_actor_location()+u.Vector(0,700,0),False,True)
   assert L.inject_lab_ground_click(player,target.get_actor_location(),False)
   key=u.Key();key.import_text('LeftShift');L.inject_target_pointer(player,key,True)
   before=L.read_test_attribute(target,'Health')
   stage('click');return
  if state['stage']=='click':
   if time.monotonic()-stamp<.3:return
   key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);stage('hit');return
  if state['stage']=='hit':
   if time.monotonic()-stamp>.15:
    key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,False)
   loss=before-L.read_test_attribute(target,'Health')
   if loss<=0:
    assert time.monotonic()-stamp<5,'No hit '+current
    return
   numbers=[]
   for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraDamageNumber,False):
    if w.get_path_name() in seen:continue
    seen.add(w.get_path_name());text=L.find_presentation_widget(w,'DamageText');assert text
    color=text.color_and_opacity.specified_color
    numbers.append(dict(text=str(text.get_text()),color=[color.r,color.g,color.b,color.a]))
   assert len(numbers)==(1 if current=='None' else 2),(current,numbers)
   assert sorted(n['text'] for n in numbers)==(['90'] if current=='None' else ['35','90']),numbers
   if current!='None':
    expected=u.get_default_object(u.load_class(None,'/Script/Umbra.UmbraSchoolStyle')).get_editor_property(current.lower())
    element=next(n for n in numbers if n['text']=='35')
    assert all(abs(a-b)<.00001 for a,b in zip(element['color'],[expected.r,expected.g,expected.b,expected.a]))
   assert abs(loss-(90 if current=='None' else 125))<.01,loss
   state['cases'].append(dict(element=current,health_loss=loss,numbers=numbers))
   if current=='Fire':state['capture_pending']=True
   stage('next')
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
