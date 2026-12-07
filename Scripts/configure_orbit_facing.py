import unreal as u,shutil,datetime,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
s=u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone').get_editor_property('skeleton')
p=u.AnimPoseExtensions.get_reference_pose(s)
a=u.AnimPoseExtensions.get_bone_pose(p,'sword_bottom',u.AnimPoseSpaces.WORLD).translation
b=u.AnimPoseExtensions.get_bone_pose(p,'sword_top',u.AnimPoseSpaces.WORLD).translation
# Broad-face normal measured from the blade portion of the exported current mesh (OBJ Y/Z converted to UE).
normal=u.Vector(-0.8388454453,0.0360844267,0.5431723788)
basis=u.MathLibrary.make_rot_from_xz(b-a,normal)
q=u.MathLibrary.quat_inversed(u.MathLibrary.conv_rotator_to_quaternion(basis))
r=u.MathLibrary.quat_rotator(q)
backup=root/'Saved/SwordStorm/Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True,exist_ok=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_SwordStorm.uasset',backup/'DA_SwordStorm.uasset')
d.set_editor_property('orbit_sword_rotation',r)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(root/'Saved/SwordStorm/orbit-facing.json').write_text(json.dumps(dict(axis=[b.x-a.x,b.y-a.y,b.z-a.z],rotation=str(r))),encoding='utf-8')
u.log('ORBIT_HILT_INWARD '+str(r))

