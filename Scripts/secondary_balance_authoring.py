"""Shared UE authoring for approved secondary prototypes in the formal pool."""
SECONDARIES=[
 ('HealthRegen','生命恢复',2),('ResourceRegen','资源恢复',2),('AbilityHaste','技能急速',2),('Thorn','荆棘',0),
 ('DodgeChance','闪避几率',1),('BlockChance','格挡几率',1),('BlockReduction','格挡减伤',1),
 ('ShieldStrength','护盾强度',1),('HealingBonus','治疗加成',2),('ShieldGeneration','护盾生成',1),('LuckyHitChance','幸运一击几率',2)]
def author_secondary_affixes():
 import unreal as u
 root='/Game/Balance/V1';result=[];tools=u.AssetToolsHelpers.get_asset_tools()
 for index,(stat,label,category) in enumerate(SECONDARIES):
  source=u.load_asset('/Game/Items/Affixes/SecondaryPrototype/DA_Affix_'+stat)
  assert source,stat
  path=root+'/DA_Affix_'+stat
  a=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.duplicate_asset('DA_Affix_'+stat,root,source)
  # Keep original identity, units, mutual exclusion and eligibility. Formal content
  # tiers currently share the approved prototype range; do not invent progression.
  tiers=[]
  for i in range(6):
   t=u.UmbraAffixTier();t.import_text(source.tiers[0].export_text())
   t.set_editor_property('tier_id','T'+str(i+1));t.set_editor_property('minimum_level',1)
   t.set_editor_property('roll_step',1. if index<4 else .01);tiers.append(t)
  for key,value in dict(family=stat,balance_category=category,family_weight=1.,scale_flat_by_item_level=False,maximum_level=30,tiers=tiers).items():a.set_editor_property(key,value)
  assert u.EditorAssetLibrary.save_loaded_asset(a,False);result.append(a)
 return result
