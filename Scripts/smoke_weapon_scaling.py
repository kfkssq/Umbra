"""PIE: equip every saved profile and allocate actual progression points; compare independently calculated AD/AP."""
import unreal as u,json,time,traceback,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
import weapon_scaling_tuning as tuning
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
out=Path(u.Paths.project_saved_dir())/'WeaponScaling';out.mkdir(exist_ok=True)
report={'checks':[],'phases':[]};keep=[]
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=N.configure_play_settings(0,1,True);start=stamp=time.monotonic();phase=-1;serial=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,label):
 assert v,label
 report['checks'].append(label)
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def identity():
 global serial
 serial+=1;g=u.Guid();g.import_text('(A=2026,B=1127,C=3700,D='+str(serial)+')');return g
def correction(x,side):
 x=max(1,min(x,99))
 if side:
  keys=[(1,0),(20,40),(50,80),(80,95),(99,100)]
  for (a,y),(b,z) in zip(keys,keys[1:]):
   if x<=b:return y+(z-y)*(x-a)/(b-a)
 if x<=18:return 25*((x-1)/17)**1.2
 if x<=60:return 25+50*(1-((60-x)/42)**1.2)
 if x<=80:return 75+(x-60)*.75
 return 90+(x-80)*20/70

def expected(w,points,upgrade=0):
 d=w.damage;power=[0.,0.]
 coeff={str(k):float(v) for k,v in d.scaling_rules.grade_coefficients.items()} if d.use_multiplicative_scaling else {}
 for c in d.channels:
  side=0 if c.type in [u.UmbraWeaponDamageType.SLASHING,u.UmbraWeaponDamageType.BLUNT,u.UmbraWeaponDamageType.PIERCING] else 1
  base=(c.min_base_damage+c.max_base_damage)/2 if c.use_damage_range else c.base_damage
  if d.use_multiplicative_scaling:
   factor=1+sum(coeff.get(str(d.combat_grades[i]),0)*correction(points[i],side)*(1+.04*min(upgrade,25)) for i in range(side*2,side*2+2))/100.
   power[side]+=base*factor
  else:
   power[side]+=base+sum(t.coefficient*points[list(u.UmbraPrimaryAttribute).index(t.attribute)] for t in c.scaling)
 # These fixtures have no generation profile: normalize their authored single-hit values to GAS power.
 return [value*w.base_attack_rate for value in power]

def tick(dt):
 global phase,stamp,ps,eq,derived,p,profiles,pc,menu
 try:
  assert time.monotonic()-start<240,'timeout'
  if phase==-1:level.editor_request_begin_play();phase=0;stamp=time.monotonic();return
  if not level.is_in_play_in_editor() or time.monotonic()-stamp<10:return
  if phase==0:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);ps=pc.player_state
   eq=ps.get_equipment_component();derived=ps.get_component_by_class(u.UmbraDerivedStatsComponent);p=ps.get_progression_component()
   for e in list(eq.get_snapshot().items):check(eq.unequip(e.slot),'Clear slot')
   profiles=[u.load_asset(x['path']) for x in json.loads((out/'assets.json').read_text(encoding='utf8'))['updated']]
   check(len(profiles)==42,'42 migrated profiles loaded from disk')
   pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
  if phase>0:
   attribute=[u.UmbraPrimaryAttribute.STRENGTH,u.UmbraPrimaryAttribute.DEXTERITY,u.UmbraPrimaryAttribute.INTELLIGENCE,u.UmbraPrimaryAttribute.FAITH][phase-1]
   p.allocate_primary(attribute,20)
  points=[L.read_test_attribute(ps,n) for n in tuning.PRIMARY]
  rows=[]
  for w in profiles:
   item=u.new_object(u.UmbraItemDefinition);item.set_editor_properties(dict(weapon=w,item_category=u.UmbraItemCategory.WEAPON,allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND]));keep.append(item)
   for upgrade in [0,10,25,99]:
    check(N.equip_scaling_test_instance(ps,item,u.UmbraEquipmentSlot.MAIN_HAND,upgrade),w.get_name()+' equip +'+str(upgrade))
    snap=derived.get_snapshot();ad,ap=expected(w,points,upgrade)
    check(snap.valid and abs(snap.attack_power-ad)<.002 and abs(snap.ability_power-ap)<.002,w.get_name()+' formula phase '+str(phase)+' +'+str(upgrade))
    rows.append(dict(weapon=w.get_path_name(),upgrade=upgrade,ad=snap.attack_power,ap=snap.ability_power,expected_ad=ad,expected_ap=ap))
  report['phases'].append(dict(points=points,results=rows))
  phase+=1
  if phase<=4:return
  check(p.primary_points==19,'80 actual progression points consumed')
  # Main/offhand sharing must retain the configured offhand fraction.
  eq.unequip(u.UmbraEquipmentSlot.MAIN_HAND)
  w=u.load_asset('/Game/Items/SchoolPilot/DA_Weapon_SwordFire');item=u.new_object(u.UmbraItemDefinition)
  item.set_editor_properties(dict(weapon=w,item_category=u.UmbraItemCategory.WEAPON,allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND]));keep.append(item)
  check(eq.equip(u.UmbraEquipmentSlot.MAIN_HAND,item,identity())==u.UmbraEquipResult.SUCCESS,'Mixed mainhand equip')
  check(N.equip_scaling_test_instance(ps,item,u.UmbraEquipmentSlot.OFF_HAND,25),'Mixed offhand +25 equip')
  snap=derived.get_snapshot();ad,ap=expected(w,points);fraction=eq.offhand_weapon_contribution
  offad,offap=expected(w,points,25)
  check(abs(snap.attack_power-ad-offad*fraction)<.002 and abs(snap.ability_power-ap-offap*fraction)<.002,'Independent +0 main and +25 offhand contribution applied once')
  eq.unequip(u.UmbraEquipmentSlot.OFF_HAND)
  check(p.grant_experience(1000000),'Earn level-up points for real allocation through soft caps')
  report['soft_caps']=[]
  for amount in [30,20,19,10]:
   p.allocate_primary(u.UmbraPrimaryAttribute.STRENGTH,amount)
   points=[L.read_test_attribute(ps,n) for n in tuning.PRIMARY]
   for upgrade in [0,25]:
    check(N.equip_scaling_test_instance(ps,item,u.UmbraEquipmentSlot.MAIN_HAND,upgrade),'Soft cap weapon equip')
    snap=derived.get_snapshot();ad,ap=expected(w,points,upgrade)
    check(snap.valid and abs(snap.attack_power-ad)<.002 and abs(snap.ability_power-ap)<.002,'Actual allocation through soft/hard cap '+str(points)+' +'+str(upgrade))
    report['soft_caps'].append(dict(points=points,upgrade=upgrade,ad=snap.attack_power,ap=snap.ability_power))
  eq.unequip(u.UmbraEquipmentSlot.MAIN_HAND);eq.unequip(u.UmbraEquipmentSlot.OFF_HAND)
  snap=derived.get_snapshot();check(snap.attack_power==10 and snap.ability_power==0,'Unequip restores unscaled unarmed')
  finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
