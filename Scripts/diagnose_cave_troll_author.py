"""Compare authored weapon orientation with clean retarget, without saving assets."""
import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text(encoding='utf-8-sig').split('\ntry:\n')[0],ns)
qinv=ns['inv'];angle=ns['angle'];xyz=ns['xyz'];rows=[]
mesh=u.load_asset('/Game/Asset/GiantGolem/Demo/Characters/MannequinUE4/Meshes/SKMannequin')
probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(mesh)
chain=[];bone='hand_r'
while bone!='None':chain.append(bone);bone=str(probe.get_parent_bone(bone))
def source_pose(anim,t):
 w=u.Transform()
 for b in reversed(chain):w=u.MathLibrary.compose_transforms(u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False),w)
 return w
original=u.load_asset('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR')
points=ns['mesh_vertices'](original)
for suffix in ['Idle','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd','AttackSwingLow01']:
 a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+suffix)
 src=u.load_asset('/Game/Asset/GiantGolem/AnimSequence/UE4/GiantGolem'+suffix)
 for alpha in [.0,.25,.5,.75,1.]:
  t=a.get_play_length()*alpha;local,w=ns['pose'](a,t);sp=source_pose(src,t);hp,hq=w['hand_r']
  desired=sp.rotation*qinv(ns['grip'].rotation)
  row=dict(clip=suffix,alpha=alpha,hand_height=hp[2],wrist_delta=angle(desired*qinv(hq)),source_hand_height=sp.translation.z,scales=[])
  for scale in [1.5,2.,2.9588437]:
   g=u.Transform(location=ns['grip'].translation,rotation=u.MathLibrary.quat_rotator(ns['grip'].rotation),scale=u.Vector(scale,scale,scale))
   bottom=min(hp[2]+ns['rotate'](desired,xyz(u.MathLibrary.transform_location(g,p)))[2] for p in points)
   row['scales'].append(dict(scale=scale,minimum=bottom))
  rows.append(row)
(P/'Saved/TrollGolemImport/AuthorComparison/orientation.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
src=u.load_asset('/Game/Asset/GiantGolem/AnimSequence/UE4/GiantGolemIdle');dst=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_Idle');t=src.get_play_length()*.25
def bone_world(anim,bone,p):
 names=[]
 while bone!='None':names.append(bone);bone=str(p.get_parent_bone(bone))
 w=u.Transform()
 for b in reversed(names):w=u.MathLibrary.compose_transforms(u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False),w)
 return w
sh=bone_world(src,'hand_r',probe);dh=bone_world(dst,'hand_r',ns['probe']);rotation=qinv(dh.rotation)*sh.rotation
names=[f+'_'+i+'_r' for f in ['index','middle','ring','pinky','thumb'] for i in ['01','02','03']]
sx=[xyz(u.MathLibrary.inverse_transform_location(sh,bone_world(src,b,probe).translation)) for b in names]
dx=[xyz(u.MathLibrary.inverse_transform_location(dh,bone_world(dst,b,ns['probe']).translation)) for b in names]
ratio=ns['probe'].get_skeletal_mesh_asset().get_bounds().box_extent.z/mesh.get_bounds().box_extent.z
candidates=[]
for scale in [ratio,2.,2.9588437]:
 offsets=[ns['sub'](d,ns['mul'](ns['rotate'](rotation,s),scale)) for s,d in zip(sx,dx)]
 offset=tuple(sum(p[i] for p in offsets)/len(offsets) for i in range(3))
 r=u.MathLibrary.quat_rotator(rotation)
 candidates.append(dict(scale=scale,location=offset,rotation=dict(pitch=r.pitch,yaw=r.yaw,roll=r.roll),rms=(sum(ns['length'](ns['sub'](p,offset))**2 for p in offsets)/len(offsets))**.5))
(P/'Saved/TrollGolemImport/AuthorComparison/grip-candidates.json').write_text(json.dumps(dict(body_height_ratio=ratio,candidates=candidates),indent=2),encoding='utf8')
