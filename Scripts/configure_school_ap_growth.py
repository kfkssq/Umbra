"""Explicit school/buff migration. Re-running overwrites only the listed tuning fields."""
import unreal as u
root='/Game/Balance/V1';path=root+'/CT_SchoolAPGrowth'
t=u.load_asset(path)
if not t:t=u.AssetToolsHelpers.get_asset_tools().create_asset('CT_SchoolAPGrowth',root,u.CurveTable,u.CurveTableFactory())
rows=['Name,1,2,3,4,5','DirectHit.AP,0.20,0.25,0.30,0.35,0.40','OrbitPerHit.Base,6,7.2,8.4,9.6,10.8','OrbitPerHit.AD,0.30,0.31,0.32,0.33,0.34','Guard.Base,50,60,70,80,90','Guard.Health,0.08,0.10,0.12,0.14,0.16','Guard.Armor,0.02,0.025,0.03,0.035,0.04','Guard.ElementResistance,0.05,0.075,0.10,0.125,0.15','Focus.Critical,0.10,0.125,0.15,0.175,0.20','Focus.Speed,0.10,0.15,0.20,0.25,0.30']
assert u.UmbraSkillEditorLibrary.fill_balance_curve_table(t,'\n'.join(rows)+'\n')
assert u.EditorAssetLibrary.save_loaded_asset(t,False)
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def curve(row):
 return put(u.ScalableFloat(1.),curve=put(u.CurveTableRowHandle(),curve_table=t,row_name=row))
for name in ['BreachSlash','SwordStorm','LeapSlam','StoneRecovery','Guard','BattleFocus']:
 d=u.load_asset('/Game/Skills/Greystone/DA_'+name)
 put(d,school_gated_fire=True)
 if name in ['Guard','BattleFocus']:
  put(d,use_school_buff_growth=True)
  if name=='Guard':put(d,guard_base=curve('Guard.Base'),guard_health_fraction=curve('Guard.Health'),guard_armor_health_fraction=curve('Guard.Armor'),guard_element_resistance=curve('Guard.ElementResistance'),guard_ap_coefficient=u.ScalableFloat(0.))
  else:put(d,focus_critical_growth=curve('Focus.Critical'),focus_attack_speed_growth=curve('Focus.Speed'),focus_enchantment_ap=curve('DirectHit.AP'))
 else:
  mapping=dict(d.enchantment_damage)
  for e,f in mapping.items():mapping[e]=put(f,power_coefficient=curve('DirectHit.AP'),delivery=u.UmbraEnchantmentDelivery.DIRECT)
  put(d,enchantment_damage=mapping,enchantment_conversion_share=0.,enchantment_extra_ap=u.ScalableFloat(0.))
  if name=='SwordStorm':
   put(d,base_damage_is_cast_total=False,base_hit_damage=put(d.base_hit_damage,minimum=curve('OrbitPerHit.Base'),maximum=curve('OrbitPerHit.Base'),power_coefficient=curve('OrbitPerHit.AD')),description='召唤环绕剑持续10秒，每次命中独立造成斩击伤害；附魔后追加对应元素的法强伤害。火焰学派开启火焰表现与燃烧状态。')
  if name=='StoneRecovery':
   # Preserve the separately approved elemental bases.
   put(d,lava_total_ap_coefficient=curve('DirectHit.AP'))
 assert u.EditorAssetLibrary.save_loaded_asset(d,False)
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from configure_elemental_bases import configure
configure()
u.SystemLibrary.quit_editor()
