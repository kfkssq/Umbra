"""Read raw/component-space motion samples, keeping source assets untouched."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyKnockback';out.mkdir(exist_ok=True)
rows=[]
for mesh,paths in [('/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full',[
 '/Game/Enemies/DarkKnight/Animation/A_DK_Knockback',
 *['/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Hit_Alert_'+n for n in ['Fwd','Bwd','Left','Right']]]),
 ('/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight',[
 '/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle',
 *['/Game/Enemies/Skeleton/Animation/A_SK_Recoil'+n+'Matched' for n in ['Front','Back','Left','Right']]])]:
 c=u.SkeletalMeshComponent();c.set_skeletal_mesh_asset(u.load_asset(mesh))
 for path in paths:
  a=u.load_asset(path)
  if not a:continue
  row={'path':path,'duration':a.get_play_length(),'additive':str(a.get_editor_property('additive_anim_type')),'samples':[]}
  for i in range(21):
   t=a.get_play_length()*i/20;cache={}
   def pose(b):
    if b not in cache:
     local=u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False);parent=str(c.get_parent_bone(b))
     cache[b]=u.MathLibrary.compose_transforms(local,pose(parent)) if parent!='None' else local
    return cache[b]
   row['samples'].append({'t':t,'bones':{b:[round(v,2) for v in [pose(b).translation.x,pose(b).translation.y,pose(b).translation.z]] for b in ['root','pelvis','head','foot_l','foot_r','hand_r']}})
  rows.append(row)
(out/'audit.json').write_text(json.dumps(rows,indent=2))
