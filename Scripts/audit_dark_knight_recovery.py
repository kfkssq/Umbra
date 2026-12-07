"""Inspect source motion timing in editor, without changing vendor assets."""
import unreal as u
import json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'DarkKnightRecovery'
out.mkdir(exist_ok=True)
root='/Game/Asset/UltimateHitReactionSystem/Animations/HitReaction/'
rows=[]
for name in ['Explosion/AS_HitReaction_Explosion_Back','Explosion/AS_HitReaction_Explosion_Front',
             'Explosion/AS_HitReaction_Explosion_Bottom','Heavy/AS_HitReaction_Heavy_Back']:
    anim=u.load_asset(root+name)
    if not anim: continue
    mesh=u.load_asset('/Game/Asset/UltimateHitReactionSystem/Demo/Mannequins/Meshes/SKM_Manny')
    c=u.SkeletalMeshComponent();c.set_skeletal_mesh_asset(mesh)
    row={'path':anim.get_path_name(),'length':anim.get_play_length(),'samples':[]}
    for i in range(int(anim.get_play_length()*4)+1):
        t=i*.25; cache={}
        def pose(b):
            if b not in cache:
                p=u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False)
                parent=str(c.get_parent_bone(b))
                cache[b]=u.MathLibrary.compose_transforms(p,pose(parent)) if parent!='None' else p
            return cache[b]
        row['samples'].append({'t':t,'bones':{b:{'xyz':[pose(b).translation.x,pose(b).translation.y,pose(b).translation.z],
            'rotation':str(pose(b).rotation.rotator())} for b in ['root','pelvis','head','foot_l','hand_r']}})
    rows.append(row)
(out/'source-poses.json').write_text(json.dumps(rows,indent=2))
u.log('DARK_KNIGHT_SOURCE_POSES_DONE')
