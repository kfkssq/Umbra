import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
r=[]
for s in ['CriticalHitKneelLoop','CriticalHitKneelStart','AttackSwingSmashDown01']:
 a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+s);b=u.load_asset('/Game/Enemies/CaveTroll/Boss/Repair/A_Repair_'+s)
 for t in [1.,min(2.5,a.get_play_length())]:
  row={'clip':s,'t':t}
  corr=ns['correction'](a,t);local,w=ns['pose'](a,t)
  row['correction_angles']={name:ns['angle'](q) for name,q in corr.items()}
  predicted=u.Transform()
  for name in ns['chain']:
   v=local[name]
   if name in corr:v.rotation=corr[name]*v.rotation
   predicted=u.MathLibrary.compose_transforms(v,predicted)
  row['predicted_min']=ns['bottom'](ns['xyz'](predicted.translation),predicted.rotation)
  raw=u.AnimPoseExtensions.get_anim_pose_at_time(a,t,u.AnimPoseEvaluationOptions(should_retarget=False))
  row['retarget_rotation_difference']={name:ns['angle'](u.AnimationLibrary.get_bone_pose_for_time(a,name,t,False).rotation*ns['inv'](u.AnimPoseExtensions.get_bone_pose(raw,name,u.AnimPoseSpaces.LOCAL).rotation)) for name in ns['joints']}
  for kind,clip in [('source',a),('repair',b)]:
   local,w=ns['pose'](clip,t);hp,hq=w['hand_r']
   opts=u.AnimPoseEvaluationOptions(optional_skeletal_mesh=ns['probe'].get_skeletal_mesh_asset())
   ap=u.AnimPoseExtensions.get_anim_pose_at_time(clip,t,opts)
   globalhand=u.AnimPoseExtensions.get_bone_pose(ap,'hand_r',u.AnimPoseSpaces.WORLD)
   row[kind]={'manual_hand':hp,'engine_hand':str(globalhand),'minimum':ns['bottom'](hp,hq)}
   transform=u.Transform()
   for name in ns['chain']:transform=u.MathLibrary.compose_transforms(local[name],transform)
   row[kind]['composed_hand']=str(transform)
  r.append(row)
(P/'Saved/TrollGolemImport/Repair/solver-diagnosis.json').write_text(json.dumps(r,indent=2),encoding='utf8')
