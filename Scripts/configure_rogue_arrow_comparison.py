"""Author only Rogue arrow presentation; preserve vendor art and combat tuning."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir())/'RogueArrowComparison'
out.mkdir(exist_ok=True)
root='/Game/Skills/Rogue/ArrowComparison'
fx='/Game/Asset/ProjectileHitVFX/NS/'
def load(p):
    a=u.load_asset(p);assert a,p
    return a
report={'vendor_systems':{},'skills':{}}
for n in ['Arrow','IceCrystal','FireBall','VenomDart','Hit_Arrow','Hit_Ice_01','Hit_Fire_01','Hit_Poison']:
    a=load(fx+'NS_'+n)
    report['vendor_systems'][n]=u.UmbraSkillEditorLibrary.inspect_survival_niagara(a)
def visual(flight,hit,scale,replace):
    v=u.UmbraArrowVisual()
    v.set_editor_properties(dict(flight=load(fx+'NS_'+flight) if flight else None,impact=load(fx+'NS_'+hit),scale=u.Vector(scale,scale,scale),impact_scale=u.Vector(.35,.35,.35),replace_arrow_mesh=replace))
    if flight=='VenomDart':
        v.set_editor_property('flight_float_parameters',{'User._ColorHUe':.5})
    return v
for name in ['RapidFire','PenetratingShot']:
    path='/Game/Skills/Rogue/DA_'+name
    backup=root+'/Rollback/DA_'+name
    if not E.does_asset_exist(backup):
        assert E.duplicate_asset(path,backup)
        assert E.save_asset(backup,False)
    d=load(path);heavy=name=='PenetratingShot'
    d.set_editor_property('arrow_base_visual',visual('Arrow' if heavy else None,'Hit_Arrow',1.,heavy))
    d.set_editor_property('arrow_school_visuals',{
        u.UmbraWeaponDamageType.COLD:visual('IceCrystal','Hit_Ice_01',1. if heavy else .65,heavy),
        u.UmbraWeaponDamageType.FIRE:visual('FireBall','Hit_Fire_01',1. if heavy else .5,heavy),
        u.UmbraWeaponDamageType.POISON:visual('MagicLanceShuriken' if heavy else 'VenomDart','Hit_Poison',1. if heavy else .65,heavy)})
    assert E.save_loaded_asset(d,False)
    report['skills'][name]={'backup':backup,'base':str(d.arrow_base_visual),'schools':str(d.arrow_school_visuals),'combat_tuning_unchanged':True}
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
