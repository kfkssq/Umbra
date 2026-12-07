"""UE-only authoring of approved prototype secondary affixes and the utility lucky-hit row."""
import unreal as u
import json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SecondaryStats';out.mkdir(exist_ok=True)
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
folder='/Game/Items/Affixes/SecondaryPrototype'
u.EditorAssetLibrary.make_directory(folder)
points=['HealthRegen','ResourceRegen','AbilityHaste','Thorn']
percent=['DodgeChance','BlockChance','BlockReduction','ShieldStrength','HealingBonus','ShieldGeneration','LuckyHitChance']
affixes=[]
for stat in points+percent:
 name='DA_Affix_'+stat;path=folder+'/'+name
 a=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else None
 if not a:
  factory=u.DataAssetFactory();factory.set_editor_property('data_asset_class',u.UmbraAffixDefinition)
  a=u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.UmbraAffixDefinition,factory)
 a.set_editor_property('affix_id',stat)
 a.set_editor_property('exclusive_group',stat)
 tier=u.UmbraAffixTier()
 lo,hi,integer=(1,6,'True') if stat in points else (.01,.06,'False')
 tier.import_text(f'(TierId="SecondaryPrototypeT1",MinimumLevel=1,Values=(AffixId="{stat}",Kind=Attribute,Attribute={stat},MinValue={lo},MaxValue={hi},TierCount=6,bIntegerValues={integer}))')
 a.set_editor_property('tiers',[tier]);assert u.EditorAssetLibrary.save_loaded_asset(a,False)
 affixes.append(a)
pools=[];changed=[]
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraAffixPool')):
 path=str(data.package_name)
 if not (path.startswith('/Game/Items/GeneratedEquipment/V2/') or path.startswith('/Game/Items/NativeAccessoriesV1/')):continue
 pool=data.get_asset();entries=list(pool.entries);added=False
 for a in affixes:
  if not any(e.affix==a for e in entries):
   e=u.UmbraAffixPoolEntry();e.set_editor_property('affix',a);e.set_editor_property('weight',1.0);entries.append(e);added=True
 if added:
  pool.set_editor_property('entries',entries);assert u.EditorAssetLibrary.save_loaded_asset(pool,False);changed.append(pool)
 pools.append(pool)
assert len(pools)==6,('Unexpected production pool coverage',len(pools))
versions={}
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraItemGenerationProfile')):
 profile=data.get_asset()
 if profile.pool in changed:
  profile.set_editor_property('rules_version',profile.rules_version+1)
  assert u.EditorAssetLibrary.save_loaded_asset(profile,False)
  versions[profile.get_path_name()]=profile.rules_version
bp=u.load_asset('/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatInfo')
assert u.UmbraSkillEditorLibrary.add_lucky_hit_row(bp)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert widgets['LuckyHitChance'].get_parent().get_name()=='UtilityRows'
(out/'assets.json').write_text(json.dumps(dict(affixes=[a.get_path_name() for a in affixes],pools=[p.get_path_name() for p in pools],versions=versions,ui_parent='UtilityRows'),ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
