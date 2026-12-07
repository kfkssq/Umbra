"""Pose-specific kneel support: raise chest, plant the unchanged axe, retain elbow space."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
globals().update({k:v for k,v in ns.items() if k not in ['P','ns','out','report']})
out=P/'Saved/TrollGolemImport/Support';out.mkdir(exist_ok=True);report={'clips':[]}
folder='/Game/Enemies/CaveTroll/Boss/Support'
def compose(local):
 w={};p=(0,0,0);q=u.Quat(0,0,0,1)
 for b in chain:
  v=local[b];p=add(p,rotate(q,xyz(v.translation)));q=q*v.rotation;w[b]=(p,q)
 return w
def slerp(a,b,t):return normal(fraction(b*inv(a),t)*a)
loop=u.load_asset(root+'/Animations/A_CT_CriticalHitKneelLoop')
base,w0=pose(loop,0.);hp,hq=w0['hand_r'];axe_q=hq*grip.rotation
heading=rotate(axe_q,(0,-1,0));flat=unit((heading[0],heading[1],0))
q1=fromto(heading,flat)*axe_q;normal_axis=rotate(q1,(0,0,1));up=(0,0,-1 if normal_axis[2]>=0 else 1)
flat_axe=fromto(normal_axis,up)*q1;flat_hand=flat_axe*inv(grip.rotation)
anchor=(hp[0]-4.,hp[1]+5.,.5-bottom((0,0,0),flat_hand))
stand=pose(idle,0.)[1]['pelvis'][0][2];low=w0['pelvis'][0][2]
def solve(local,w,target,desired):
 sp,sq=w['upperarm_r'];ep,eq=w['lowerarm_r'];hp,hq=w['hand_r']
 l1=length(sub(ep,sp));l2=length(sub(hp,ep));d=length(sub(target,sp));direction=unit(sub(target,sp))
 if d>=(l1+l2)*.98:
  d=(l1+l2)*.98;target=add(sp,mul(direction,d))
 assert abs(l1-l2)<d,(d,l1,l2)
 pole=unit(sub(sub(ep,sp),mul(direction,dot(sub(ep,sp),direction))))
 x=(l1*l1-l2*l2+d*d)/(2*d);elbow=add(sp,add(mul(direction,x),mul(pole,math.sqrt(max(0,l1*l1-x*x)))))
 dq=fromto(sub(ep,sp),sub(elbow,sp));uq=dq*sq
 lq=fromto(rotate(dq,sub(hp,ep)),sub(target,elbow))*dq*eq
 # Put pronation around the forearm axis into the forearm, not a collapsed wrist.
 axis=unit(sub(target,elbow));delta=normal(desired*inv(lq*local['hand_r'].rotation))
 projection=dot((delta.x,delta.y,delta.z),axis)
 twist=normal(u.Quat(*mul(axis,projection),delta.w));lq=limit(twist,70.)*lq
 parent=w[str(probe.get_parent_bone('upperarm_r'))][1]
 return {'upperarm_r':inv(parent)*uq,'lowerarm_r':inv(uq)*lq,'hand_r':inv(lq)*desired},d
try:
 for suffix in ['CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
  source=u.load_asset(root+'/Animations/A_CT_'+suffix);path=folder+'/A_Support_'+suffix
  target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  frames=round(source.get_play_length()*60);tracks={b:[[],[],[]] for b in bones};metrics=[]
  for i in range(frames+1):
   t=min(i/60,source.get_play_length());local,raw=pose(source,t)
   weight=max(0.,min(1.,(stand-raw['pelvis'][0][2])/(stand-low)))
   # Chest extension is distributed, keeping the pelvis/knee support already present in the source.
   for name,degree in [('spine_01',10.),('spine_02',6.),('spine_03',4.)]:
    w=compose(local);parent=w[str(probe.get_parent_bone(name))][1];axis=rotate(w['root'][1],(1,0,0))
    local[name].rotation=inv(parent)*axis_quat(axis,degree*weight)*parent*local[name].rotation
   w=compose(local);hp,hq=w['hand_r'];goal=add(mul(hp,1-weight),mul(anchor,weight));desired=slerp(hq,flat_hand,weight)
   if weight>.0001:rotations,d=solve(local,w,goal,desired)
   else:rotations={};d=length(sub(hp,w['upperarm_r'][0]))
   for name,q in rotations.items():local[name].rotation=q
   final=compose(local)
   # Keep the planted axe clear while its orientation releases during get-up.
   for _ in range(8):
    deficit=.5-bottom(*final['hand_r'])
    if deficit<.001:break
    goal=add(final['hand_r'][0],(0,0,deficit+.02))
    rotations,d=solve(local,final,goal,desired)
    for name,q in rotations.items():local[name].rotation=q
    final=compose(local)
   if i%30==0:
    a=sub(final['upperarm_r'][0],final['lowerarm_r'][0]);b=sub(final['hand_r'][0],final['lowerarm_r'][0])
    metrics.append(dict(t=t,weight=weight,shoulder=final['upperarm_r'][0],hand=final['hand_r'][0],elbow_angle=math.degrees(math.acos(max(-1,min(1,dot(unit(a),unit(b)))))),weapon_min=bottom(*final['hand_r'])))
   for name,track in tracks.items():
    v=local[name] if name in local else u.AnimationLibrary.get_bone_pose_for_time(source,name,t,False)
    if name in fingers:v.rotation=fingers[name]
    if name=='root':v.translation=u.Vector();v.rotation=u.Quat(0,0,0,1)
    track[0].append(v.translation);track[1].append(v.rotation);track[2].append(v.scale3d)
  ctl=target.controller;ctl.open_bracket('Kneel chest and planted axe support');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for name,track in tracks.items():assert ctl.set_bone_track_keys(name,*track)
  ctl.close_bracket();target.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));assert E.save_loaded_asset(target,False)
  report['clips'].append(dict(suffix=suffix,path=path,metrics=metrics))
 report.update(result='passed',anchor=anchor)
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
