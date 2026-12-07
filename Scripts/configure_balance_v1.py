"""Run with the matching UE editor after building. Idempotent initial balance authoring."""
import unreal as u
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.project_dir())/'Scripts'))
import balance_v1_data as d
from six_rarity_authoring import source_rank, configure_profile

ROOT='/Game/Balance/V1'
tools=u.AssetToolsHelpers.get_asset_tools()
u.EditorAssetLibrary.make_directory(ROOT)
changed=[]
def put(o, **values):
    for k,v in values.items(): o.set_editor_property(k,v)
    return o
def save(a):
    assert u.EditorAssetLibrary.save_loaded_asset(a,False), a.get_path_name()
    changed.append(a.get_path_name())
def asset(name, cls):
    path=ROOT+'/'+name
    if u.EditorAssetLibrary.does_asset_exist(path): return u.load_asset(path)
    f=u.DataAssetFactory();f.set_editor_property('data_asset_class',cls)
    return tools.create_asset(name,ROOT,cls,f)
def curve(name, rows):
    path=ROOT+'/'+name
    a=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name,ROOT,u.CurveTable,u.CurveTableFactory())
    keys=sorted(next(iter(rows.values())))
    csv='Name,'+','.join(map(str,keys))+'\n'+'\n'.join(n+','+','.join(str(v[k]) for k in keys) for n,v in rows.items())+'\n'
    assert u.UmbraSkillEditorLibrary.fill_balance_curve_table(a,csv)
    save(a);return a

character=curve('CT_CharacterGrowth',d.character_rows())
enemy=curve('CT_EnemyGrowth',d.enemy_rows())
skills=curve('CT_SkillGrowth',d.skill_rows())
# The attachment supplies no replacement grade coefficients. Identity benefit retains
# grade/K ownership on each weapon; existing non-linear curves are sampled below.
attribute_rows={p:{i:i for i in range(0,1001)} for p in ['Strength','Dexterity','Intelligence','Faith']}
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
scalings=[]
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraWeaponScalingRules')):
    if not str(data.package_name).startswith('/Game/'): continue
    rules=data.get_asset(); rows={}
    for primary,old in rules.benefit_curves.items():
        if old:
            row=str(data.asset_name)+'.'+str(primary).split('.')[-1]
            attribute_rows[row]={i:old.get_float_value(float(i)) for i in range(0,1001)}
            rows[primary]=row
    scalings.append((rules,rows))
weapon_scalings=[]
primary_names=['Strength','Dexterity','Intelligence','Faith']
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraWeaponProfile')):
    if not str(data.package_name).startswith('/Game/Items/'): continue
    weapon=data.get_asset();damage=weapon.damage;channels=list(damage.channels)
    mappings=[]
    for ci,ch in enumerate(channels):
        for ti,term in enumerate(ch.scaling):
            primary=next(p for p in primary_names if term.attribute==getattr(u.UmbraPrimaryAttribute,p.upper()))
            row=primary
            if term.point_curve:
                row=str(data.asset_name)+f'.{ci}.{ti}.'+primary
                attribute_rows[row]={i:term.point_curve.get_float_value(float(i)) for i in range(1001)}
            mappings.append((ci,ti,row))
    if mappings: weapon_scalings.append((weapon,mappings))
attributes=curve('CT_AttributeScaling',attribute_rows)
for weapon,mappings in weapon_scalings:
    damage=weapon.damage;channels=list(damage.channels)
    for ci,ti,row in mappings:
        ch=channels[ci];terms=list(ch.scaling);value=u.ScalableFloat(1.)
        value.set_editor_property('curve',put(u.CurveTableRowHandle(),curve_table=attributes,row_name=row))
        terms[ti].set_editor_property('point_benefit',value);ch.set_editor_property('scaling',terms);channels[ci]=ch
    damage.set_editor_property('channels',channels);weapon.set_editor_property('damage',damage);save(weapon)
for rules,rows in scalings:
    if rows: put(rules,benefit_table=attributes,benefit_rows=rows);save(rules)

balance=asset('DA_GenerationBalance',u.UmbraGenerationBalance)
bands=[]
for i in range(4):
    bands.append(put(u.UmbraGenerationBand(),minimum_level=[1,11,21,30][i],challenge=i==3,tier_weights=d.TIER_WEIGHTS[i],rarity_weights=d.RARITY_WEIGHTS[i]))
slot_enum={'MainHand':u.UmbraEquipmentSlot.MAIN_HAND,'OffHand':u.UmbraEquipmentSlot.OFF_HAND,'Head':u.UmbraEquipmentSlot.HEAD,'Chest':u.UmbraEquipmentSlot.CHEST,'Hands':u.UmbraEquipmentSlot.HANDS,'Legs':u.UmbraEquipmentSlot.LEGS}
relic_slots=[u.UmbraEquipmentSlot.AMULET,u.UmbraEquipmentSlot.AMULET2,u.UmbraEquipmentSlot.RING1,u.UmbraEquipmentSlot.RING2]
category_weights={slot_enum[k]:u.Vector(*v) for k,v in d.SLOT_CATEGORIES.items() if k!='Relic'}
category_weights.update({s:u.Vector(*d.SLOT_CATEGORIES['Relic']) for s in relic_slots})
put(balance,bands=bands,slot_category_weights=category_weights,rarity_affix_counts=d.AFFIX_COUNTS,boss_rarity_weights=[0.,0.,75.,25.],weapon_base_damage=55.,weapon_damage_per_level=6.75);save(balance)

all_slots=list(slot_enum.values())+relic_slots
def slots(*names):
    return [slot_enum[n] for n in names if n!='Relic']+(relic_slots if 'Relic' in names else [])
definitions=[]
def affix(name,family,target,allowed,school=''):
    data=d.FAMILIES[family]; a=asset('DA_Affix_'+name,u.UmbraAffixDefinition)
    tiers=[]; divisor=100 if data['unit'] in ('percent','percentage_points') else 1
    for i,(lo,hi) in enumerate(data['ranges']):
        t=u.UmbraAffixTier()
        t.import_text(f'(TierId="T{i+1}",MinimumLevel=1,RollStep={data["step"]/divisor},Values=(AffixId="BalanceV1.{name}",SchoolBudgetGroup="{school}",{target},MinValue={lo/divisor},MaxValue={hi/divisor}))')
        tiers.append(t)
    put(a,affix_id='BalanceV1.'+name,family=family,balance_category=data['category'],family_weight=1.,scale_flat_by_item_level=data['unit']=='points_scaled',slots=allowed,maximum_level=30,tiers=tiers)
    save(a);definitions.append(a)

# Primary attributes come from character allocation, not the random affix pool.
affix('MaxHealth','MaxHealth','Kind=Attribute,Attribute=MaxHealth',slots('Head','Chest','Legs'))
affix('Armor','Defense','Kind=Attribute,Attribute=Armor',slots('OffHand','Chest','Legs'))
affix('MagicResistance','Defense','Kind=Attribute,Attribute=MagicResistance',slots('OffHand','Head','Chest'))
for p in ['AttackPowerBonus','AbilityPowerBonus']: affix(p,'Panel','Kind=Attribute,Attribute='+p,slots('MainHand','OffHand'))
types=['Slashing','Blunt','Piercing','Fire','Lightning','Cold','Radiant','Poison','Shadow']
for t in types:
    affix(t+'Damage','TypedDamage',f'Kind=Damage,DamageBonus=(Bucket=Additive,AttackSource=Any,Types=({t}))',slots('MainHand','OffHand','Head','Hands','Legs','Relic'),'BalanceV1.A')
    affix(t+'Resistance','Resistance',f'Kind=Attribute,Attribute={t}Resistance',slots('OffHand','Head','Chest','Hands','Legs','Relic'),'BalanceV1.Resistance')
affix('VulnerableDamage','ConditionalDamage','Kind=Damage,DamageBonus=(Bucket=Additive,bRequiresVulnerable=True)',slots('Relic'))
affix('CriticalDamage','CriticalDamage','Kind=Damage,DamageBonus=(Bucket=Additive,bRequiresCritical=True)',slots('MainHand','Hands'))
for name,allowed in [('CriticalChance',slots('MainHand','Hands')),('AttackSpeed',slots('MainHand','Hands')),('MoveSpeedBonus',slots('Legs')),('CooldownReduction',slots('Head','Relic')),('ResourceCostReduction',slots('OffHand','Relic'))]:
    affix(name,'MoveSpeed' if name=='MoveSpeedBonus' else name,'Kind=Attribute,Attribute='+name,allowed)
from secondary_balance_authoring import author_secondary_affixes
definitions.extend(author_secondary_affixes())
pool=asset('DA_AffixPool',u.UmbraAffixPool)
put(pool,entries=[put(u.UmbraAffixPoolEntry(),affix=a,weight=1.) for a in definitions]);save(pool)

school=u.load_asset('/Game/Items/Rules/DA_SchoolRules_Prototype')
refs=[r for r in school.budget_references if not str(r.budget_group).startswith('BalanceV1.')]
for group,res,denom in [('BalanceV1.A',False,.20),('BalanceV1.Resistance',True,.15)]:
    for i in range(1,7): refs.append(put(u.UmbraSchoolBudgetReference(),budget_group=group,affix_tier_id='T'+str(i),resistance=res,reference_value=denom))
put(school,use_budget_groups=True,compare_damage_and_resistance=True,budget_references=refs);save(school)

profile=asset('DA_Generation_Equipment',u.UmbraItemGenerationProfile)
old=u.load_asset('/Game/Items/GeneratedEquipment/V2/DA_Generation_Armor')
rarities=[]
for rarity,count in zip([u.UmbraItemRarity.COMMON,u.UmbraItemRarity.MAGIC,u.UmbraItemRarity.RARE,u.UmbraItemRarity.LEGENDARY],d.AFFIX_COUNTS):
    candidates=[r for r in old.rarities if r.rarity==rarity]
    row=candidates[0] if candidates else u.UmbraGenerationRarity()
    put(row,rarity=rarity,affix_count=count,weight=1.)
    rarities.append(row)
put(profile,balance=balance,pool=pool,minimum_level=1,maximum_level=30,rarity_from_affix_count=False,rarities=rarities)
configure_profile(profile);save(profile)

source=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
snapshot_path=ROOT+'/DA_Loot_PreBalance'
catalog=u.load_asset(snapshot_path) if u.EditorAssetLibrary.does_asset_exist(snapshot_path) else tools.duplicate_asset('DA_Loot_PreBalance',ROOT,source)
save(catalog)
cats=list(catalog.categories)
materials=[]
for cat in cats:
    if cat.category!=u.UmbraItemCategory.MATERIAL: continue
    chance=float(cat.weight)/sum(float(c.weight) for c in cats)
    for group in cat.types:
        total=sum(float(e.weight) for e in group.templates if e.weight>0)
        if total<=0:continue
        for entry in group.templates:
            if entry.weight>0:materials.append(put(u.UmbraLootEntry(),item_definition=entry.item_definition,weight=group.weight*entry.weight/total,drop_chance=chance,min_count=1,max_count=1))
for cat in cats:
    if cat.category==u.UmbraItemCategory.MATERIAL:
        cat.set_editor_property('weight',0.);continue
    groups=list(cat.types)
    for group in groups:
        templates=[]
        for entry in group.templates:
            item=entry.item_definition
            if entry.weight<=0 or not item or not item.equipping_enabled: continue
            if cat.category==u.UmbraItemCategory.WEAPON and not item.weapon: continue
            # Preserve original art/base element allocation; separate main/off pools get
            # distinct slot identities, so their different affix categories are unambiguous.
            item_slots=list(item.get_allowed_equipment_slots())
            if cat.category==u.UmbraItemCategory.WEAPON:
                original_weight=entry.weight
                for hand,weight in [('MainHand',.7),('OffHand',.3)]:
                    name='DA_Item_'+str(item.definition_id).replace('.','_').replace('/','_')+'_'+hand
                    path=ROOT+'/'+name
                    clone=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.duplicate_asset(name,ROOT,item)
                    put(clone,definition_id='BalanceV1.'+name,generation_profile=profile,source_rarity=source_rank(item)[0],allowed_slots=[slot_enum[hand]],affix_roll_configs=[],primary_bonuses=u.UmbraPrimaryValues(),attribute_bonuses=[],damage_bonuses=[])
                    save(clone);templates.append(put(u.UmbraLootTemplate(),item_definition=clone,weight=original_weight*weight))
            else:
                put(item,generation_profile=profile,source_rarity=source_rank(item)[0],affix_roll_configs=[],primary_bonuses=u.UmbraPrimaryValues(),attribute_bonuses=[],damage_bonuses=[])
                for slot_name,armor in d.ARMOR_BASE.items():
                    if slot_enum[slot_name] in item_slots: item.set_editor_property('armor',float(armor))
                save(item);templates.append(entry)
        put(group,templates=templates,weight=(1. if cat.category==u.UmbraItemCategory.ARMOR else group.weight) if templates else 0.)
    cat.set_editor_property('types',groups)

tables={}
for kind,row in d.ENEMIES.items():
    table=source if kind=='Normal' else asset('DA_Loot_'+kind,u.UmbraLootTable)
    kindcats=[]
    for cat in cats:
        # Struct values are copied on assignment by UE.
        index={u.UmbraItemCategory.WEAPON:0,u.UmbraItemCategory.ARMOR:1,u.UmbraItemCategory.ACCESSORY:2}.get(cat.category)
        cat.set_editor_property('weight',float(row['categories'][index]) if index is not None else 0.)
        kindcats.append(cat)
    tags=u.GameplayTagContainer()
    if kind!='Normal': tags.import_text('(GameplayTags=((TagName="Loot.Source.'+kind+'")))')
    put(table,use_type_groups=True,categories=kindcats,equipment_drop_chance=row['extra_chance'] if kind=='Normal' else 1.,min_equipment_count=max(1,row['guaranteed']),max_equipment_count=max(1,row['guaranteed']),extra_equipment_chance=row['extra_chance'] if kind=='Elite' else 0.,generation_source_tags=tags,entries=materials)
    save(table);tables[kind]=table

damage_rules=asset('DA_DamageRules',u.UmbraDamageRules)
put(damage_rules,use_percentage_resistance=True,defense_k=100.,defense_k_per_attacker_level=10.,maximum_type_resistance=.7,base_critical_multiplier=1.5,base_vulnerable_multiplier=1.2);save(damage_rules)

def scalable(row):
    value=u.ScalableFloat(1.)
    value.set_editor_property('curve',put(u.CurveTableRowHandle(),curve_table=skills,row_name=row))
    return value
for name in ['BreachSlash','SwordStorm','LeapSlam','StoneRecovery','Guard']:
    skill=u.load_asset('/Game/Skills/Greystone/DA_'+name)
    # The newer per-hit/school revision owns these assets; never restore obsolete cast totals.
    if skill.get_editor_property('school_gated_fire'): continue
    damage=skill.damage;typed=damage.typed;put(typed,rules=damage_rules,use_damage_buckets=True);damage.set_editor_property('typed',typed);skill.set_editor_property('damage',damage)
    if name=='Guard':
        put(skill,use_guard_growth=True,guard_base=scalable('Guard.Base'),guard_ap_coefficient=scalable('Guard.AP'),guard_max_health_coefficient=.08)
        if not u.EditorAssetLibrary.get_metadata_tag(skill,'BalanceV1ResistanceUnits'):
            skill.set_editor_property('guard_physical_resistance',skill.guard_physical_resistance/100.)
            u.EditorAssetLibrary.set_metadata_tag(skill,'BalanceV1ResistanceUnits','fraction')
    else:
        formula=skill.base_hit_damage
        put(formula,minimum=scalable(name+'.Base'),maximum=scalable(name+'.Base'),power_coefficient=scalable(name+'.AD'))
        put(skill,use_level_damage=True,base_hit_damage=formula,base_damage_is_cast_total=name=='SwordStorm')
        # No unapproved universal element bonus. Existing authored mutations retain their formula.
        enchantments=dict(skill.enchantment_damage)
        for element in types[3:]:
            key=getattr(u.UmbraWeaponDamageType,element.upper())
            if key not in enchantments: enchantments[key]=put(u.UmbraSkillDamageFormula(),minimum=u.ScalableFloat(0.),maximum=u.ScalableFloat(0.),power_coefficient=u.ScalableFloat(0.))
        skill.set_editor_property('enchantment_damage',enchantments)
        if name=='LeapSlam': put(skill,enchantment_conversion_share=.20,enchantment_extra_ap=u.ScalableFloat(.20))
        if name=='StoneRecovery': put(skill,use_lava_total_growth=True,lava_total_base=scalable(name+'.LavaBase'),lava_total_ap_coefficient=scalable(name+'.LavaAP'))
    save(skill)

# Configure actual PlayerState and enemy class defaults; map-placed overrides are read back.
blueprints=registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Engine','Blueprint'))
for data in blueprints:
    if not str(data.package_name).startswith('/Game/') or str(data.package_name).startswith('/Game/Asset/'): continue
    bp=data.get_asset(); cls=bp.generated_class()
    if not cls: continue
    cdo=u.get_default_object(cls)
    if isinstance(cdo,u.UmbraPlayerState):
        growth=cdo.get_progression_component();put(growth,character_growth=character,max_level=30);save(bp)
        for ability_class in cdo.get_editor_property('initial_abilities'):
            ability=u.get_default_object(ability_class)
            if not isinstance(ability,u.UmbraBasicAttackAbility): continue
            damage=ability.get_editor_property('damage_config');typed=damage.typed
            channel=put(u.UmbraAttackDamageChannel(),type=u.UmbraWeaponDamageType.SLASHING,base_damage=0.,attack_power_coefficient=1.,ability_power_coefficient=0.)
            put(typed,model=u.UmbraDamageModel.EXPLICIT_CHANNELS,channels=[channel],rules=damage_rules,use_damage_buckets=True)
            damage.set_editor_property('typed',typed);ability.set_editor_property('damage_config',damage)
            ability.set_editor_property('resource_on_hit',8.)
            ability.set_editor_property('base_attack_interval',1.)
            ability_bp=u.load_asset(ability_class.get_path_name().split('.')[0])
            if ability_bp: save(ability_bp)
    elif isinstance(cdo,u.UmbraEnemyBasicAttackAbility):
        damage=cdo.get_editor_property('damage_config');typed=damage.typed
        if typed.model==u.UmbraDamageModel.LEGACY:
            channel=put(u.UmbraAttackDamageChannel(),type=u.UmbraWeaponDamageType.BLUNT if damage.damage_type==u.UmbraDamageType.PHYSICAL else u.UmbraWeaponDamageType.FIRE,base_damage=0.,attack_power_coefficient=damage.attack_power_coefficient,ability_power_coefficient=damage.ability_power_coefficient)
            put(typed,model=u.UmbraDamageModel.EXPLICIT_CHANNELS,channels=[channel])
        put(typed,rules=damage_rules,use_damage_buckets=True);damage.set_editor_property('typed',typed)
        cdo.set_editor_property('damage_config',damage);save(bp)
    elif isinstance(cdo,u.UmbraEnemyCharacter):
        put(cdo,enemy_growth=enemy)
        # Existing source tags decide class; no inference from asset filenames.
        tags=str(cdo.loot_source_tags)
        kind='Boss' if 'Loot.Source.Boss' in tags else 'Elite' if 'Loot.Source.Elite' in tags else 'Normal'
        put(cdo,experience_multiplier=float(d.ENEMIES[kind]['xp_multiplier']))
        if cdo.loot_table==source: cdo.set_editor_property('loot_table',tables[kind])
        save(bp)

report=Path(u.Paths.project_saved_dir())/'BalanceV1';report.mkdir(exist_ok=True)
(report/'assets.json').write_text(json.dumps({'assets':sorted(set(changed)),'skill_mapping':d.skill_rows(),'supplemental':'Existing combat timing/grade coefficients retained; family and concrete weights 1; undefined branches remain unpurchasable.'},ensure_ascii=False,indent=2),encoding='utf-8')
u.log('BALANCE_V1_ASSETS_SAVED '+str(len(set(changed))))

# Apply the equipment progression layer after the legacy V1 authoring pass.
import runpy
runpy.run_path(str(Path(u.Paths.project_dir())/'Scripts/configure_equipment_progression.py'))
