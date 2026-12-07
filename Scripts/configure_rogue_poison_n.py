"""Change only penetrating-shot Poison flight to user-selected N. Audit stock tail controls."""
import unreal as u,json,hashlib
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueGiantArrow'
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
path='/Game/Skills/Rogue/DA_PenetratingShot'
backup='/Game/Skills/Rogue/ArrowComparison/Rollback/DA_PenetratingShot_BeforeN'
d=u.load_asset(path);assert d
report={'before':str(d.get_editor_property('arrow_school_visuals')),'sources':{}}
if not E.does_asset_exist(backup):
 assert E.duplicate_asset(path,backup)
 assert E.save_asset(backup,False)
rows=d.get_editor_property('arrow_school_visuals')
v=rows[u.UmbraWeaponDamageType.POISON]
n=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/NS_MagicLanceShuriken');assert n
v.set_editor_property('flight',n)
rows[u.UmbraWeaponDamageType.POISON]=v
d.set_editor_property('arrow_school_visuals',rows)
assert E.save_loaded_asset(d,False)
report['after']=str(d.get_editor_property('arrow_school_visuals'))
report['backup']=backup
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for name in ['Arrow','IceCrystal','FireBall','MagicLanceShuriken']:
 asset=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/NS_'+name)
 params=u.UmbraSkillEditorLibrary.inspect_survival_niagara(asset)
 c=u.NiagaraFunctionLibrary.spawn_system_at_location(world,asset,u.Vector(0,0,-10000),u.Rotator(),u.Vector(1,1,1),False,False)
 values={}
 if c:
  for line in params.splitlines():
   key,_,kind=line.partition(':')
   if kind=='NiagaraFloat':values[key]=str(c.get_variable_float(key))
  c.destroy_component(c)
 report['sources'][name]={'parameters':params,'defaults':values}
(out/'N-configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
