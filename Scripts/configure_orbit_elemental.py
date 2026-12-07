import unreal as u,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/OrbitElemental';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(a):
 p=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if p.exists():
  dst=backup/p.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
def copy(src,name):
 dst='/Game/Skills/Greystone/FX/'+name
 return u.load_asset(dst) if u.EditorAssetLibrary.does_asset_exist(dst) else u.EditorAssetLibrary.duplicate_asset('/Game/Asset/SlashTrailElemental/'+src,dst)
trail=copy('Niagara/SlashTrail/NS_SlashTrail_Fire','NS_OrbitSword_RedTrail')
body=copy('Niagara/Sword/NS_Sword_Fire','NS_OrbitSword_RedAura')
for a,b in [(trail,True),(body,False)]:
 assert u.UmbraSkillEditorLibrary.configure_elemental_orbit(a,b);save(a)
parent=copy('Material/M_Weapon_Fire','M_OrbitSword_Enchant')
# Overlay is a second pass; original sword material slots remain intact.
parent.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
parent.set_editor_property('two_sided',True)
u.MaterialEditingLibrary.connect_material_property(u.MaterialEditingLibrary.get_material_property_input_node(parent,u.MaterialProperty.MP_OPACITY_MASK),'',u.MaterialProperty.MP_OPACITY)
u.MaterialEditingLibrary.recompile_material(parent);save(parent)
p='/Game/Skills/Greystone/FX/MI_OrbitSword_RedEnchant'
mi=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset('MI_OrbitSword_RedEnchant','/Game/Skills/Greystone/FX',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
u.MaterialEditingLibrary.set_material_instance_parent(mi,parent)
u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'Color',u.LinearColor(5.,.025,.01,1.));save(mi)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');d.set_editor_properties(dict(orbit_trail_niagara=trail,orbit_sword_niagara=body,orbit_sword_overlay=mi,orbit_enchant_color=u.LinearColor(8.,.04,.015,1.)))
save(d)
u.log('ORBIT_ELEMENTAL_CONFIGURED')
