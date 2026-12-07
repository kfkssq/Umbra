"""Water-based poison: hue-only art adaptation, original materials and full emitters retained."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/OrbitPoisonWater';out.mkdir(exist_ok=True)
vendor=root/'Content/Asset/SlashTrailElemental'
def hashes():return {str(p.relative_to(vendor)):hashlib.sha256(p.read_bytes()).hexdigest() for p in vendor.rglob('*.uasset')}
before=hashes()
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
mesh=next(a for a in actors if a.get_name()=='SkeletalMeshActor_12').get_component_by_class(u.SkeletalMeshComponent)
aura=next(a for a in actors if a.get_name()=='NiagaraActor_3').get_component_by_class(u.NiagaraComponent)
assert mesh.get_material(0).get_name()=='MI_Weapon_Water' and aura.get_asset().get_name()=='NS_Sword_Water'
folder='/Game/Skills/Greystone/FX/'
def dup(source,name):
 path=folder+name
 return u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.EditorAssetLibrary.duplicate_asset(source,path)
def save(a):assert u.EditorAssetLibrary.save_loaded_asset(a,False),a.get_path_name()
# Permute existing channels: keep peak brightness, alpha, and channel contrast unchanged.
material=dup(mesh.get_material(0).get_path_name().split('.')[0],'MI_OrbitSword_PoisonWater')
color=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mesh.get_material(0),'Color')
u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material,'Color',u.LinearColor(color.g,color.b,color.r,color.a))
actual=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(material,'Color')
assert abs(actual.r-color.g)<.001 and abs(actual.g-color.b)<.001 and abs(actual.b-color.r)<.001
save(material);mesh.set_material(0,material)
aura_copy=dup(aura.get_asset().get_path_name().split('.')[0],'NS_OrbitSword_PoisonWaterAura')
assert u.UmbraSkillEditorLibrary.set_original_orbit_color(aura_copy,u.LinearColor(2555,5555,555,1))
save(aura_copy);aura.set_asset(aura_copy);aura.set_variable_linear_color('User.Color',u.LinearColor(2555,5555,555,1))
bp=u.UmbraSkillEditorLibrary.create_original_orbit_visual(mesh,aura,folder+'BP_OrbitSword_PoisonWater');assert bp;save(bp)
trail=dup('/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Water','NS_OrbitSword_PoisonWaterTrail')
assert u.UmbraSkillEditorLibrary.set_original_orbit_color(trail,u.LinearColor(14,24,1,1))
assert u.UmbraSkillEditorLibrary.extend_original_orbit_trail(trail)
assert u.UmbraSkillEditorLibrary.bind_original_fire_trail(trail)
save(trail)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');styles=dict(d.orbit_school_visuals);style=styles[u.UmbraWeaponDamageType.POISON]
style.set_editor_properties(dict(source_visual=bp.generated_class(),source_rotation=u.Rotator(pitch=-90,yaw=0,roll=0),trail=trail,source_trail_cleanup_delay=3.2))
styles[u.UmbraWeaponDamageType.POISON]=style;d.set_editor_property('orbit_school_visuals',styles);save(d)
report=u.UmbraSkillEditorLibrary.filter_wave_emitters(trail,[])
(out/'configured_trail.txt').write_text(report,encoding='utf8')
assert before==hashes(),'vendor assets changed'
(out/'configuration.json').write_text(json.dumps(dict(prefab=bp.get_path_name(),trail=trail.get_path_name(),aura=aura_copy.get_path_name(),material=material.get_path_name(),vendor_hashes_unchanged=True,vendor_asset_count=len(before),colors=dict(trail=[14,24,1,1],aura=[2555,5555,555,1],sword=[color.g,color.b,color.r,color.a])),indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()


