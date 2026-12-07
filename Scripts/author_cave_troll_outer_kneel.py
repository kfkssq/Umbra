"""Static grip and outside-knee placement samples. No gameplay publication."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
out=P/'Saved/TrollGolemImport/OuterKneel';out.mkdir(parents=True,exist_ok=True);report={}
def segment_distance(p,a,b):
 ab=sub(b,a);t=max(0,min(1,dot(sub(p,a),ab)/max(dot(ab,ab),1e-8)));return length(sub(p,add(a,mul(ab,t))))
try:
 source=u.load_asset(root+'/Boss/Playable/A_Playable_CriticalHitKneelLoop');raw=original(source,1.);rw=compose(raw)
 grip_source=u.load_asset(root+'/Boss/Playable/A_Playable_Idle');grip_pose=original(grip_source,1.)
 # Fit fingers in the mesh bind hand frame. Each digit has one flexion plane;
 # the old per-finger source-pose blending is not used.
 bind={b:u.Transform(location=u.Vector(*reference[b]['p']),rotation=u.MathLibrary.quat_rotator(u.Quat(*reference[b]['q'])),scale=u.Vector(*reference[b]['s'])) for b in bones}
 bw=compose(bind);hp,hq=bw['hand_r'];center=add(hp,rotate(hq,xyz(u.MathLibrary.transform_location(grip,u.Vector(-1,78,0)))))
 shaft=rotate(hq*grip.rotation,(0,1,0));axes={};finger_report=[]
 for finger in ['index','middle','ring','pinky','thumb']:
  names=[finger+'_%02d_r'%i for i in [1,2,3]]
  for b in names:grip_pose[b].rotation=u.Quat(*reference[b]['q'])
  rootpoint=bw[names[0]][0];tipdir=unit(sub(bw[names[2]][0],bw[names[1]][0]));tip=add(bw[names[2]][0],mul(tipdir,7.))
  closest=add(center,mul(shaft,dot(sub(rootpoint,center),shaft)))
  normal_axis=unit(cross(sub(tip,rootpoint),sub(closest,rootpoint)))
  for b in names:axes[b]=rotate(inv(bw[b][1]),normal_axis)
  angles=[0.,0.,0.]
  def finger_cost(values):
   pose=dict(bind)
   for j,b in enumerate(names):
    pose[b]=u.Transform(location=u.Vector(*reference[b]['p']),rotation=u.MathLibrary.quat_rotator(u.Quat(*reference[b]['q'])*axis_quat(axes[b],values[j])),scale=u.Vector(1,1,1))
   w=compose(pose);last=w[names[2]];end=add(last[0],rotate(last[1],rotate(inv(bw[names[2]][1]),mul(tipdir,7.))))
   # Bone centers sit outside the wooden handle, leaving room for finger flesh.
   radii=[length(sub(p,add(center,mul(shaft,dot(sub(p,center),shaft))))) for p in [w[names[1]][0],w[names[2]][0],end]]
   return (radii[-1]-7.)**2+.3*(radii[1]-9.)**2+sum(max(0,6-r)**2*20 for r in radii)+.003*sum(v*v for v in values)
  for step in [20,10,5,2]:
   for repeat in range(3):
    for j in range(3):
     options=[]
     for v in [max(0,angles[j]-step),angles[j],min([65,85,65][j],angles[j]+step)]:
      trial=angles.copy();trial[j]=v;options.append((finger_cost(trial),trial))
     angles=min(options,key=lambda v:v[0])[1]
  for j,b in enumerate(names):grip_pose[b].rotation=u.Quat(*reference[b]['q'])*axis_quat(axes[b],angles[j])
  finger_report.append(dict(finger=finger,flex_degrees=angles,cost=finger_cost(angles)))
 grip_fingers={b:grip_pose[b].rotation for b in fingers}
 # Avoid the leg volumes before selecting a pose. Hand/axe may float; they
 # are never pulled inward simply to satisfy a ground-contact objective.
 legs=[(rw['thigh_'+side][0],rw['calf_'+side][0],22.) for side in ['r','l']]+[(rw['calf_'+side][0],rw['foot_'+side][0],18.) for side in ['r','l']]
 shoulder=rw['upperarm_r'][0];hand,handq=rw['hand_r'];candidates=[]
 for yaw in [-150,-120,-90,-60,-30,0,30,60,90,120,150,180]:
  desired=axis_quat((0,0,1),yaw)*handq
  for dx in [-65,-50,-35]:
   for dy in [0,20,40]:
    for z in [30,45,60]:
     goal=(shoulder[0]+dx,shoulder[1]+dy,z)
     if min(segment_distance(goal,a,b)-r for a,b,r in legs)<20:continue
     if bottom(goal,desired)<1:continue
     points=[add(goal,rotate(desired,p)) for p in vertices[::12]]
     clearance=min(segment_distance(p,a,b)-r for p in points for a,b,r in legs)
     if clearance<6:continue
     local=original(source,1.);elbow=solve(local,goal,desired)
     if elbow is None or not 85<elbow<160:continue
     wrist=angle(normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q']))))
     if wrist>30:continue
     score=wrist*wrist+length(sub(goal,hand))*.8+abs(elbow-130)*.5
     candidates.append((score,local,dict(goal=goal,elbow=elbow,wrist=wrist,leg_clearance=clearance,yaw=yaw)))
 assert candidates,'No outside-knee pose found; do not publish an inward fallback'
 _,local,metrics=min(candidates,key=lambda v:v[0]);twist_correction(local,raw)
 for b,q in grip_fingers.items():local[b].rotation=q
 # Empty hand gets the mesh reference fingers, not the axe grip.
 for b in bones:
  if b.endswith('_l') and b.startswith(('thumb_','index_','middle_','ring_','pinky_')):local[b].rotation=u.Quat(*reference[b]['q'])
 paths=[]
 for label,pose in [('OuterKneel',local),('HandleGrip',grip_pose)]:
  path=folder+'/A_Study_'+label;asset=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  ctl=asset.controller;ctl.open_bracket('Static outside-knee and bounded finger study');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=60))
  for b,v in pose.items():assert ctl.set_bone_track_keys(b,[v.translation]*61,[v.rotation]*61,[v.scale3d]*61)
  ctl.close_bracket();assert E.save_loaded_asset(asset,False);paths.append(path)
 report=dict(result='passed',paths=paths,pose=metrics,fingers=finger_report,scope='Static candidate only; leg capsule clearance is approximate, visual review required')
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')

