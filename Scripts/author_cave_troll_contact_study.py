"""Author isolated strike/support key poses with explicit contact and joint constraints."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
globals().update({k:v for k,v in ns.items() if k not in ['P','ns','report','out']})
out=P/'Saved/TrollGolemImport/ContactStudy';out.mkdir(parents=True,exist_ok=True)
study=json.loads((P/'Saved/TrollGolemImport/GripStudy/study.json').read_text());g=study['grip']
grip=u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1))
vertices=[xyz(u.MathLibrary.transform_location(grip,v)) for v in mesh_vertices(weapon)];ns.update(grip=grip,vertices=vertices)
grip_anim=u.load_asset('/Game/Enemies/CaveTroll/Boss/Study/A_Study_GripIdle')
fingers={b:u.AnimationLibrary.get_bone_pose_for_time(grip_anim,b,1.,False).rotation for b in fingers}
report={'poses':[]};folder='/Game/Enemies/CaveTroll/Boss/Study'
reference=json.loads((P/'Saved/TrollGolemImport/SkinAudit/audit.json').read_text())
reference={b['name']:b['local'] for b in reference['bones']}
def compose(local):
 w={}
 for b in bones:
  v=local[b];parent=str(probe.get_parent_bone(b));p,q=w.get(parent,((0,0,0),u.Quat(0,0,0,1)))
  w[b]=(add(p,rotate(q,xyz(v.translation))),q*v.rotation)
 return w
def original(a,t):
 local={b:u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False) for b in bones}
 local['root'].translation=u.Vector();local['root'].rotation=u.Quat(0,0,0,1)
 return local
def solve(local,target,desired):
 w=compose(local);sp,sq=w['upperarm_r'];ep,eq=w['lowerarm_r'];hp,hq=w['hand_r']
 l1=length(sub(ep,sp));l2=length(sub(hp,ep));d=length(sub(target,sp))
 if not abs(l1-l2)+.1<d<(l1+l2)*.98:return None
 direction=unit(sub(target,sp));plane=sub(sub(ep,sp),mul(direction,dot(sub(ep,sp),direction)))
 if globals().get('continuous_plane'):
  previous=globals().get('plane_previous')
  if previous is not None:
   projected=sub(previous,mul(direction,dot(previous,direction)))
   if length(plane)<.1:plane=projected
   elif dot(plane,projected)<0:plane=mul(plane,-1)
  if length(plane)>.1:globals()['plane_previous']=unit(plane)
 if length(plane)<.1:return None
 x=(l1*l1-l2*l2+d*d)/(2*d);elbow=add(sp,add(mul(direction,x),mul(unit(plane),math.sqrt(max(0,l1*l1-x*x)))))
 dq=fromto(sub(ep,sp),sub(elbow,sp));uq=dq*sq;lq=fromto(rotate(dq,sub(hp,ep)),sub(target,elbow))*dq*eq
 # Resolve pronation around the actual forearm axis before asking the wrist
 # to match the weapon. The previous solver put this entire rotation in hand_r.
 wanted=desired*inv(u.Quat(*reference['hand_r']['q']))
 delta=normal(wanted*inv(lq));axis=unit(sub(target,elbow))
 axial=dot((delta.x,delta.y,delta.z),axis)
 if axial*axial+delta.w*delta.w>1e-8:
  lq=normal(u.Quat(*mul(axis,axial),delta.w))*lq
 parent=w[str(probe.get_parent_bone('upperarm_r'))][1]
 local['upperarm_r'].rotation=inv(parent)*uq;local['lowerarm_r'].rotation=inv(uq)*lq;local['hand_r'].rotation=inv(lq)*desired
 return math.degrees(math.acos(max(-1,min(1,(l1*l1+l2*l2-d*d)/(2*l1*l2)))))
def twist_correction(local,raw):
 for main,child,helper in [('upperarm_r','lowerarm_r','upperarm_twist_01_r'),('lowerarm_r','hand_r','lowerarm_twist_01_r')]:
  delta=normal(inv(raw[main].rotation)*local[main].rotation);axis=unit(xyz(local[child].translation));v=dot((delta.x,delta.y,delta.z),axis)
  q=normal(u.Quat(*mul(axis,v),delta.w));local[helper].rotation=inv(fraction(q,.5))*raw[helper].rotation
 # The distal forearm helper follows half the wrist's residual pronation,
 # measured against this mesh's bind pose, rather than copied source axes.
 delta=normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q'])))
 axis=unit(xyz(local['hand_r'].translation));v=dot((delta.x,delta.y,delta.z),axis)
 if v*v+delta.w*delta.w>1e-8:
  local['lowerarm_twist_01_r'].rotation=fraction(normal(u.Quat(*mul(axis,v),delta.w)),.5)*u.Quat(*reference['lowerarm_twist_01_r']['q'])
skin=json.loads((P/'Saved/TrollGolemImport/SkinAudit/geometry.json').read_text());skin_bones={b['index']:b for b in skin['bones']}
grip_world=compose(original(grip_anim,1.));hand_p,hand_q=grip_world['hand_r'];hand_surface=[]
hand_indices={b['index'] for b in skin['bones'] if b['name']=='hand_r' or b['name'] in fingers}
for vertex in skin['vertices']:
 if sum(weight for index,weight in vertex['w'] if index in hand_indices)<.99:continue
 point=(0,0,0)
 for index,weight in vertex['w']:
  bone=skin_bones[index];ref=bone['world'];p,q=grip_world[bone['name']]
  bone_local=rotate(inv(u.Quat(*ref['q'])),sub(vertex['p'],ref['p']))
  point=add(point,mul(add(p,rotate(q,bone_local)),weight))
 hand_surface.append(rotate(inv(hand_q),sub(point,hand_p)))
try:
 for label,suffix,t in [('SmashContact','AttackSwingSmashDown01',2.13),('KneelContact','CriticalHitKneelLoop',1.)]:
  a=u.load_asset(root+'/Animations/A_CT_'+suffix);raw=original(a,t);raw_w=compose(raw);hp,hq=raw_w['hand_r'];candidates=[]
  if label.startswith('Smash'):rolls=[0,5,10,15,20]
  else:
   aq=hq*grip.rotation;shaft=rotate(aq,(0,-1,0));flat=unit((shaft[0],shaft[1],0));flatten=fromto(shaft,flat)
   blade_normal=rotate(flatten*aq,(0,0,1))
   lay=math.degrees(math.atan2(dot(flat,cross(blade_normal,(0,0,1))),dot(blade_normal,(0,0,1))))
   rolls=[lay-10,lay,lay+10,lay+170,lay+180,lay+190]
  for roll in rolls:
   if label.startswith('Smash'):
    heading=rotate(hq*grip.rotation,(0,-1,0));pitch_axis=unit(cross(heading,(0,0,1)));desired=axis_quat(pitch_axis,-roll)*hq
   else:
    aq=hq*grip.rotation;axis=rotate(aq,(0,-1,0));flat=unit((axis[0],axis[1],0));desired=axis_quat(flat,roll)*fromto(axis,flat)*hq
   z=.8-bottom((0,0,0),desired)
   skin_height=min(z+rotate(desired,p)[2] for p in hand_surface)
   if skin_height<.2:continue
   for extension in (range(0,36,5) if label.startswith('Smash') else range(-15,31,5)):
    for dx in ([-12,0,12] if label.startswith('Smash') else [-24,-12,0,12,24]):
     for dy in ([-12,0,12] if label.startswith('Smash') else [-24,-12,0,12,24]):
      local=original(a,t)
      for b,f in [('spine_01',.5),('spine_02',.3),('spine_03',.2)]:
       w=compose(local);pq=w[str(probe.get_parent_bone(b))][1];local[b].rotation=inv(pq)*axis_quat((1,0,0),extension*f)*pq*local[b].rotation
      elbow=solve(local,(hp[0]+dx,hp[1]+dy,z),desired)
      if elbow is None or not 65<elbow<155:continue
      dev={b:angle(normal(local[b].rotation*inv(raw[b].rotation))) for b in joints}
      wrist=angle(normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q']))))
      if dev['upperarm_r']>45 or dev['lowerarm_r']>85 or wrist>30:continue
      score=dev['upperarm_r']**2+.5*dev['lowerarm_r']**2+6*wrist*wrist+.5*extension**2+dx*dx+dy*dy+roll*roll*.2
      candidates.append((score,local,dict(extension=extension,roll=roll,dx=dx,dy=dy,elbow=elbow,deviation=dev,wrist_from_bind=wrist,hand_skin_min_z=skin_height,hand_target=[hp[0]+dx,hp[1]+dy,z])))
  assert candidates,(label,'no anatomically bounded contact candidate')
  _,local,metrics=min(candidates,key=lambda v:v[0]);twist_correction(local,raw)
  for b,q in fingers.items():local[b].rotation=q
  path=folder+'/A_Study_'+label;target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(idle.get_path_name(),path)
  ctl=target.controller;ctl.open_bracket('Contact key pose with bounded joints and twist compensation');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=60))
  for b,v in local.items():assert ctl.set_bone_track_keys(b,[v.translation]*61,[v.rotation]*61,[v.scale3d]*61)
  ctl.close_bracket();assert E.save_loaded_asset(target,False)
  report['poses'].append(dict(label=label,path=path,source=suffix,time=t,candidates=len(candidates),metrics=metrics))
 report['result']='passed'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'study.json').write_text(json.dumps(report,indent=2),encoding='utf8')
