import unreal as u,json,shutil,datetime
from pathlib import Path
s=u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone').get_editor_property('skeleton')
p=u.AnimPoseExtensions.get_reference_pose(s)
a=u.AnimPoseExtensions.get_bone_pose(p,'sword_bottom',u.AnimPoseSpaces.WORLD).translation
b=u.AnimPoseExtensions.get_bone_pose(p,'sword_top',u.AnimPoseSpaces.WORLD).translation
r=dict(bottom=[a.x,a.y,a.z],top=[b.x,b.y,b.z])
Path(u.Paths.project_saved_dir()+'SwordStorm/orbit-axis.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
u.log(str(r))
