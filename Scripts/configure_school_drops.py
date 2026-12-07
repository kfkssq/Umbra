"""UE-only stage-one content migration. Run baseline audit before applying. Prototype tuning."""
import unreal as u, json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
import weapon_scaling_tuning
out=Path(u.Paths.project_saved_dir())/'SchoolDrops';out.mkdir(exist_ok=True)
assert (out/'before.json').exists(),'Run Umbra.Items.SchoolDropAudit before migration'
folder='/Game/Items/SchoolPilot';tools=u.AssetToolsHelpers.get_asset_tools()
u.EditorAssetLibrary.make_directory(folder)
changed=[]
def save(a):
 assert u.EditorAssetLibrary.save_loaded_asset(a,False),a.get_path_name()
 changed.append(a.get_path_name())
def asset(name,cls):
 path=folder+'/'+name
 if u.EditorAssetLibrary.does_asset_exist(path):return u.load_asset(path)
 f=u.DataAssetFactory();f.set_editor_property('data_asset_class',cls)
 return tools.create_asset(name,folder,cls,f)
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
elements=['Fire','Lightning','Cold','Radiant','Poison','Shadow']
names=['火焰','雷电','寒冷','光耀','毒素','暗影']
rules=u.load_asset('/Game/Items/Rules/DA_SchoolRules_Prototype')
refs=[]
for group,res,denom in [('School.A.Shared',False,.06),('School.Resistance.Shared',True,6),('School.A.LegacyFire',False,.3)]:
 for tier in ['T1','T2'] if group!='School.A.LegacyFire' else ['T1']:
  refs.append(put(u.UmbraSchoolBudgetReference(),budget_group=group,affix_tier_id=tier,resistance=res,reference_value=denom*(2 if tier=='T2' else 1)))
fire=u.load_asset('/Game/Items/GeneratedEquipment/V2/Affixes/DA_Affix_FireA')
aliases={str(fire.affix_id):'School.A.LegacyFire'}
tiers=list(fire.tiers)
for t in tiers:
 v=t.values;v.set_editor_property('school_budget_group','School.A.LegacyFire');t.set_editor_property('values',v)
fire.set_editor_property('tiers',tiers);save(fire)
affixes=[]
for element in elements:
 for res in [False,True]:
  kind='Resistance' if res else 'A';identity='SchoolPilot.'+element+kind
  a=asset('DA_Affix_'+element+kind,u.UmbraAffixDefinition)
  ts=[]
  for tier,level,factor in [('T1',1,1),('T2',10,2)]:
   t=u.UmbraAffixTier();group='School.Resistance.Shared' if res else 'School.A.Shared'
   values=f'Kind=Attribute,Attribute={element}Resistance' if res else f'Kind=Damage,DamageBonus=(Bucket=Additive,AttackSource=Any,Types=({element}))'
   lo,hi=(2*factor,6*factor) if res else (.02*factor,.06*factor)
   t.import_text(f'(TierId="{tier}",MinimumLevel={level},Values=(AffixId="{identity}",SchoolBudgetGroup="{group}",{values},MinValue={lo},MaxValue={hi},ExplicitValues=({lo},{lo*2},{hi})))')
   ts.append(t)
  put(a,affix_id=identity,tiers=ts,categories=[u.UmbraItemCategory.ARMOR],slots=[u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS,u.UmbraEquipmentSlot.OFF_HAND])
  save(a);affixes.append(a)
pool=u.load_asset('/Game/Items/GeneratedEquipment/V2/DA_Pool_Armor')
entries=[e for e in pool.entries if not str(e.affix.affix_id).startswith('SchoolPilot.')]
weight=float(os.environ.get('UMBRA_SCHOOL_WEIGHT','0.34'))
for a in affixes:entries.append(put(u.UmbraAffixPoolEntry(),affix=a,weight=weight))
pool.set_editor_property('entries',entries);save(pool)
profile=u.load_asset('/Game/Items/GeneratedEquipment/V2/DA_Generation_Armor')
if not u.EditorAssetLibrary.get_metadata_tag(profile,'SchoolPilotMigrated'):
 profile.set_editor_property('rules_version',profile.rules_version+1)
 u.EditorAssetLibrary.set_metadata_tag(profile,'SchoolPilotMigrated','1')
save(profile)
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraItemGenerationProfile')):
 p=data.get_asset()
 if not str(data.package_name).startswith('/Game/Items/GeneratedEquipment/V2/') or not p.pool:continue
 if any(e.affix==fire for e in p.pool.entries):
  if not u.EditorAssetLibrary.get_metadata_tag(p,'SchoolPilotMigrated'):
   p.set_editor_property('rules_version',p.rules_version+1);u.EditorAssetLibrary.set_metadata_tag(p,'SchoolPilotMigrated','1')
  save(p)
put(rules,use_budget_groups=True,budget_references=refs,legacy_affix_budget_groups=aliases);save(rules)
scaling=asset('DA_Scaling_NonePrototype',u.UmbraWeaponScalingRules)
put(scaling,physical_k=100.,magical_k=100.);save(scaling)
table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype');cats=list(table.categories)
weaponcat=next(c for c in cats if c.category==u.UmbraItemCategory.WEAPON)
groups=list(weaponcat.types);torch=next(g for g in groups if g.weapon_type==u.UmbraWeaponType.TORCH)
templates=[t for t in torch.templates if not str(t.item_definition.definition_id).startswith('SchoolPilot.')]
source=templates[0].item_definition
for element,cn in zip(elements,names):
 wp=asset('DA_Weapon_'+element,u.UmbraWeaponProfile)
 ch=put(u.UmbraWeaponDamageChannel(),type=getattr(u.UmbraWeaponDamageType,element.upper()),use_damage_range=True,min_base_damage=10.,max_base_damage=20.)
 put(wp,damage=put(u.UmbraWeaponDamageProfile(),use_multiplicative_scaling=True,scaling_rules=scaling,channels=[ch]));wp.set_editor_properties(weapon_scaling_tuning.fields(wp.damage,wp.get_name().removeprefix('DA_Weapon_'),True));save(wp)
 name='DA_Item_'+element;path=folder+'/'+name
 item=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.duplicate_asset(name,folder,source)
 put(item,definition_id='SchoolPilot.'+element,display_name=cn+'学派火把（原型）',weapon=wp,
     allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND],equipping_enabled=True)
 save(item);templates.append(put(u.UmbraLootTemplate(),item_definition=item,weight=1.))
torch.set_editor_property('templates',templates);weaponcat.set_editor_property('types',groups);table.set_editor_property('categories',cats);save(table)
# Mixed swords split their existing 20..30 budget: 60% physical, 40% elemental.
sword=next(g for g in groups if g.weapon_type==u.UmbraWeaponType.ONE_HANDED_SWORD)
st=[t for t in sword.templates if not str(t.item_definition.definition_id).startswith('SchoolPilot.')]
ss=st[0].item_definition
for element,cn in zip(elements,names):
 wp=asset('DA_Weapon_Sword'+element,u.UmbraWeaponProfile)
 channels=[put(u.UmbraWeaponDamageChannel(),type=t,use_damage_range=True,min_base_damage=lo,max_base_damage=hi) for t,lo,hi in [(u.UmbraWeaponDamageType.SLASHING,12.,18.),(getattr(u.UmbraWeaponDamageType,element.upper()),8.,12.)]]
 put(wp,damage=put(u.UmbraWeaponDamageProfile(),use_multiplicative_scaling=True,scaling_rules=scaling,channels=channels));wp.set_editor_properties(weapon_scaling_tuning.fields(wp.damage,wp.get_name().removeprefix('DA_Weapon_'),True));save(wp)
 name='DA_Item_Sword'+element;path=folder+'/'+name
 item=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.duplicate_asset(name,folder,ss)
 put(item,definition_id='SchoolPilot.Sword'+element,display_name=cn+'学派直剑（原型）',weapon=wp,allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND],equipping_enabled=True)
 save(item);st.append(put(u.UmbraLootTemplate(),item_definition=item,weight=1.))
sword.set_editor_property('templates',st);weaponcat.set_editor_property('types',groups);table.set_editor_property('categories',cats);save(table)
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
ps=u.get_default_object(bp.generated_class());eq=ps.get_equipment_component()
if eq.offhand_weapon_contribution<0:
 eq.set_editor_property('offhand_weapon_contribution',.5)
 u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
(out/'assets.json').write_text(json.dumps(dict(changed=changed,weight=weight,pilot_levels=[1,10],weapon_budget=[10,20],offhand_prototype=float(eq.offhand_weapon_contribution)),ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
