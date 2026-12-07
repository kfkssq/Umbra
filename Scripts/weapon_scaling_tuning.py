"""Weapon scaling tuning. UE editor only; runtime reads the saved assets."""
import unreal as u
import equipment_progression_data
ROOT='/Game/Balance/V1'
RULE_PATH=ROOT+'/DA_WeaponScaling'
PRIMARY=('Strength','Dexterity','Intelligence','Faith')
COEFFICIENTS={'D':.40,'C':.75,'B':1.10,'A':1.50,'S':1.85}
UPGRADE_PER_LEVEL=.04
MAX_UPGRADE=25

def benefit(points, magical=False):
 """ER-inspired correction graphs 0/4; percent units, constant beyond 99.
 Physical graph uses original segment easing, elemental graph is piecewise linear.
 Separate from CT_AttributeScaling, which still owns legacy additive weapons.
 """
 stages=[(1,0,1),(20,40,1),(50,80,1),(80,95,1),(99,100,1)] if magical else [(1,0,1.2),(18,25,-1.2),(60,75,1),(80,90,1),(150,110,1)]
 x=max(1.,min(float(points),99.))
 for a,b in zip(stages,stages[1:]):
  if x<=b[0]:
   t=(x-a[0])/(b[0]-a[0]);f=t**a[2] if a[2]>=0 else 1-(1-t)**(-a[2])
   return a[1]+(b[1]-a[1])*f
 return stages[-1][1]
# Order: strength, dexterity, intelligence, faith. None contributes zero.
PHYSICAL={
 'Dagger':('D','B'), 'Twinblade':('C','C'), 'OneHandedMace':('B','D'),
 'TwoHandedMace':('A','None'), 'Flail':('D','B'), 'OneHandedAxe':('B','D'),
 'TwoHandedAxe':('A','None'), 'Spear':('D','B'), 'Halberd':('C','C'),
 'Scythe':('D','B'), 'Whip':('None','A'), 'OneHandedSword':('C','C'),
 'TwoHandedSword':('B','D'), 'Fist':('B','D'), 'Claw':('D','B'),
 'ColossalWeapon':('A','None'), 'Rapier':('None','A'),
 'HeavyThrustingSword':('C','C'), 'Katana':('D','B')}
MAGICAL={'Fire':('C','C'),'Lightning':('D','B'),'Cold':('B','D'),
 'Radiant':('None','A'),'Poison':('B','D'),'Shadow':('C','C')}

def grades(kind, school=False):
 if school:
  sword=kind.startswith('Sword');element=kind[5:] if sword else kind
  return ('C','C')+MAGICAL[element] if sword else ('None','None')+MAGICAL[element]
 if kind=='Torch':return ('None','None')+MAGICAL['Fire']
 return PHYSICAL[kind]+('None','None')

def fields(damage, kind, school=False):
 rules=u.load_asset(RULE_PATH)
 assert rules,'Run configure_weapon_scaling.py before generating weapons'
 names=grades(kind,school)
 damage.set_editor_properties(dict(use_multiplicative_scaling=True,scaling_rules=rules,
  combat_grades=[getattr(u.UmbraScalingGrade,n.upper()) for n in names]))
 assert all(not ch.scaling for ch in damage.channels),'Preserve explicitly authored legacy scaling'
 result={'damage':damage,'base_attack_rate':1. if school else equipment_progression_data.RATES.get(kind,1.)}
 for name,grade in zip(PRIMARY,names):
  value=u.UmbraScalingGradeOverride();value.set_editor_properties(dict(override=True,grade=getattr(u.UmbraScalingGrade,grade.upper())))
  result[name.lower()+'_grade']=value
 return result
