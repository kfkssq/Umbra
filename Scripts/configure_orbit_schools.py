"""Author five orbit school cosmetics through UE; leaves all combat and fire tuning intact."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitSchools';out.mkdir(exist_ok=True)
root='/Game/Skills/Greystone/FX/'
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
styles=u.load_asset('/Game/UI/Skills/DA_SchoolBannerStyles').get_editor_property('schools')
rows=[('Lightning','Electric',u.UmbraWeaponDamageType.LIGHTNING),('Cold','Ice',u.UmbraWeaponDamageType.COLD),('Radiant','Mystic',u.UmbraWeaponDamageType.RADIANT),('Poison','Water',u.UmbraWeaponDamageType.POISON),('Shadow','Dark',u.UmbraWeaponDamageType.SHADOW)]
def duplicate(src,name):
 path=root+name
 a=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.EditorAssetLibrary.duplicate_asset(src,path)
 assert a,path
 return a
def save(a):assert u.EditorAssetLibrary.save_loaded_asset(a,False),a.get_path_name()
visuals=dict(d.orbit_school_visuals);report={}
for name,source,element in rows:
 color=styles[element].get_editor_property('emblem_color')
 trail=duplicate(d.orbit_trail_niagara.get_path_name().split('.')[0],'NS_OrbitSword_'+name+'Trail')
 aura=duplicate('/Game/Asset/SlashTrailElemental/Niagara/Sword/NS_Sword_'+source,'NS_OrbitSword_'+name+'Aura')
 assert u.UmbraSkillEditorLibrary.configure_orbit_school_aura(aura)
 overlay=duplicate(d.orbit_sword_overlay.get_path_name().split('.')[0],'MI_OrbitSword_'+name+'Enchant')
 u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(overlay,'Color',u.LinearColor(color.r*2,color.g*2,color.b*2,1))
 for a in [trail,aura,overlay]:save(a)
 v=u.UmbraOrbitSchoolVisual();v.set_editor_properties(dict(trail=trail,aura=aura,overlay=overlay,trail_material=d.orbit_trail_material,color=color,glow_intensity=2.,aura_intensity=12.))
 visuals[element]=v
 report[name]=dict(source=source,color=str(color),trail=trail.get_path_name(),aura=aura.get_path_name(),overlay=overlay.get_path_name())
d.set_editor_property('orbit_school_visuals',visuals);save(d)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('ORBIT_SCHOOLS_CONFIGURED')
# Continue into a real PIE test in this editor process.
exec(compile((Path(u.Paths.project_dir())/'Scripts/smoke_orbit_schools.py').read_text(encoding='utf8'),'smoke_orbit_schools.py','exec'))
