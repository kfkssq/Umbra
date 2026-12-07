"""Rendered PIE: real attack ability, authoritative damage and resource recovery for three cadences."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'EquipmentProgression';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True);started=time.monotonic();stage='start';stamp=0;keep=[]
report={'cases':[]};rates=[.75,1.,1.6];index=0
audit=json.loads((out/'assets.json').read_text(encoding='utf8'))
assert audit['result']=='passed'
for row in audit['items']:
 item=u.load_asset(row['path']);assert item,row['path']
 if 'source_weight' in row:
  assert abs(item.source_weight-row['source_weight'])<.0001,row['path']
  assert abs(item.weight-row['gameplay_weight'])<.0001,row['path']
 if 'base_attack_rate' in row:
  assert abs(item.weapon.base_attack_rate-row['base_attack_rate'])<.0001,row['path']
  assert set(item.get_allowed_equipment_slots())=={u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND},row['path']
 if 'armor' in row:
  assert abs(item.armor-row['armor'])<.0001 and abs(item.magic_resistance-row['magic_resistance'])<.0001,row['path']
  assert item.scale_intrinsic_magic_resistance,row['path']
report['reloaded_definitions']=len(audit['items'])
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,stamp,player,owner,eq,derived,target,index,case
 try:
  assert time.monotonic()-started<150,stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);owner=player.player_state
   eq=owner.get_equipment_component();derived=owner.get_component_by_class(u.UmbraDerivedStatsComponent)
   for entry in list(eq.get_snapshot().items):eq.unequip(entry.slot)
   target=L.prepare_skill_test(world);assert target
   for stat in ['Armor','MagicResistance','SlashingResistance','BluntResistance','PiercingResistance','Shield','DodgeChance','BlockChance']:
    assert L.set_skill_test_attribute(target,stat,0.),stat
   for stat,value in [('CriticalChance',0.),('AttackSpeed',1.),('ResourceRegen',0.),('LuckyHitChance',0.)]:assert L.set_skill_test_attribute(player,stat,value),stat
   target.set_actor_location(player.get_actor_location()+u.Vector(0,100,0),False,True)
   u.SystemLibrary.execute_console_command(world,'umbra.Attack.Log 1');stage='next'
  if stage=='next':
   if index==len(rates):finish();return
   rate=rates[index]
   w=u.new_object(u.UmbraWeaponProfile);c=u.UmbraWeaponDamageChannel();c.set_editor_properties(dict(type=u.UmbraWeaponDamageType.SLASHING,base_damage=100./rate))
   damage=u.UmbraWeaponDamageProfile();damage.set_editor_property('channels',[c]);w.set_editor_properties(dict(damage=damage,base_attack_rate=rate))
   item=u.new_object(u.UmbraItemDefinition);item.set_editor_properties(dict(weapon=w,item_category=u.UmbraItemCategory.WEAPON,allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND]))
   keep.extend([w,item]);guid=u.Guid();guid.import_text(f'(A=2026,B=1127,C=5,D={index+1})')
   assert eq.equip(u.UmbraEquipmentSlot.MAIN_HAND,item,guid)==u.UmbraEquipResult.SUCCESS
   snap=derived.get_snapshot();assert abs(snap.attack_power-100)<.01,(snap.attack_power,rate)
   L.set_skill_test_attribute(target,'Health',10000.);L.set_skill_test_attribute(player,'Resource',0.)
   case=dict(rate=rate,normalized_ad=snap.attack_power,expected_damage=100./rate,expected_resource=8./rate)
   assert L.start_audio_test_attack(player,target)
   stamp=u.GameplayStatics.get_time_seconds(player);stage='hit';return
  if stage=='hit':
   if u.GameplayStatics.get_time_seconds(player)-stamp<2.:return
   case.update(damage=10000.-L.read_test_attribute(target,'Health'),resource=L.read_test_attribute(player,'Resource'))
   report['cases'].append(case)
   assert abs(case['damage']-case['expected_damage'])<.05,case
   assert abs(case['resource']-case['expected_resource'])<.05,case
   index+=1;stage='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
