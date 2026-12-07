import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SwordStorm';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 o=u.load_asset(p);assert o,p;return o
def save(o):
 src=root/'Content'/(o.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(o,False)
bp=load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');mesh=u.get_default_object(bp.generated_class()).get_component_by_class(u.SkeletalMeshComponent)
p='/Game/Skills/Greystone/SM_Greystone_OrbitSword'
weapon=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.EditorAssetLibrary.duplicate_asset('/Game/ParagonGreystone/FX/Meshes/Heroes/Greystone/SM_Greystone_Blade_01',p)
report=u.UmbraSkillEditorLibrary.extract_orbit_sword(mesh.get_editor_property('skeletal_mesh_asset'),weapon)
(out/'orbit-extraction.txt').write_text(report,encoding='utf-8');assert report.startswith('OK'),report
save(weapon)
p='/Game/Skills/Greystone/AM_SwordStorm_Summon'
m=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.EditorAssetLibrary.duplicate_asset('/Game/Skills/Greystone/AM_SwordStorm',p)
a=load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Ability_E')
assert u.UmbraSkillEditorLibrary.configure_orbit_summon(m,a);save(m)
# Calibrate the signed hilt-to-tip axis, not just the unsigned longest bounds axis.
pose=u.AnimPoseExtensions.get_reference_pose(mesh.get_editor_property('skeletal_mesh_asset').get_editor_property('skeleton'))
hilt=u.AnimPoseExtensions.get_bone_pose(pose,'sword_bottom',u.AnimPoseSpaces.WORLD).translation
tip=u.AnimPoseExtensions.get_bone_pose(pose,'sword_top',u.AnimPoseSpaces.WORLD).translation
# Current Greystone blade broad-face normal; recalibrate after replacing the source weapon geometry.
normal=u.Vector(-0.8388454453,0.0360844267,0.5431723788)
rotation=u.MathLibrary.quat_rotator(u.MathLibrary.quat_inversed(u.MathLibrary.conv_rotator_to_quaternion(u.MathLibrary.make_rot_from_xz(tip-hilt,normal))))
d=load('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_properties(dict(display_name='环绕剑',orbit_sword=True,orbit_duration=10.,orbit_sword_mesh=weapon,orbit_radius=180.,orbit_height=0.,orbit_period=1.05,orbit_hit_radius=55.,orbit_sword_rotation=rotation,orbit_sword_scale=u.Vector(1,1,1),montage=m,channel_while_held=False,sync_storm_to_animation=False,active_effect=None,active_niagara=None))
save(d)
u.log('ORBIT_SWORD_CONFIGURED '+report)



