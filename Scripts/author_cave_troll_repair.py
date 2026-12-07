"""Create isolated repair clips from clean retargets. No old contact corrections are reused."""
import unreal as u,json,math,itertools,traceback,sys
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Repair';out.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'Scripts'))
from cave_troll_geometry import vertices as mesh_vertices
cfg=json.loads((P/'Scripts/CaveTrollRepair.json').read_text());gripcfg=json.loads((P/'Scripts/CaveTrollGrip.json').read_text())
E=u.EditorAssetLibrary;root='/Game/Enemies/CaveTroll';dest=root+'/Boss/Repair';report={'clips':[],'turns':[]}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def length(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/max(length(a),1e-8))
def xyz(v):return (v.x,v.y,v.z)
def inv(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
def rotate(q,p):return xyz(q*u.Quat(*p,0)*inv(q))
def normal(q):
 n=math.sqrt(q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w);return u.Quat(q.x/n,q.y/n,q.z/n,q.w/n)
def fromto(a,b):
 a=unit(a);b=unit(b);v=cross(a,b);w=1+dot(a,b)
 if w<1e-7:v=unit(cross(a,(0,0,1) if abs(a[2])<.9 else (0,1,0)));w=0
 return normal(u.Quat(*v,w))
def fraction(q,t):
 if q.w<0:q=u.Quat(-q.x,-q.y,-q.z,-q.w)
 a=math.acos(max(-1,min(1,q.w)));s=math.sin(a)
 if abs(s)<1e-8:return u.Quat(0,0,0,1)
 f=math.sin(a*t)/s;return u.Quat(q.x*f,q.y*f,q.z*f,math.cos(a*t))
def angle(q):return math.degrees(2*math.acos(min(1,abs(q.w))))
def limit(q,degrees):return fraction(q,min(1,degrees/max(.001,angle(q))))
probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
bones=[str(probe.get_bone_name(i)) for i in range(probe.get_num_bones())]
chain=[];name='hand_r'
while name!='None':chain.append(name);name=str(probe.get_parent_bone(name))
chain.reverse();joints=['upperarm_r','lowerarm_r','hand_r']
weapon=u.load_asset(cfg['weapon_mesh'])
assert weapon
club=u.StaticMeshComponent();club.set_static_mesh(weapon);lo,hi=club.get_local_bounds()
grip=u.Transform(location=u.Vector(*gripcfg['location']),rotation=u.Rotator(**gripcfg['rotation']),scale=u.Vector(*cfg['weapon_scale']))
vertices=[xyz(u.MathLibrary.transform_location(grip,v)) for v in mesh_vertices(weapon)]
axis=rotate(grip.rotation,(0,0,1));headpoint=max(vertices,key=lambda v:dot(v,axis));idle=u.load_asset(root+'/Animations/A_CT_Idle')
fingers={b:u.AnimationLibrary.get_bone_pose_for_time(idle,b,1.,False).rotation for b in bones if b.endswith('_r') and any(b.startswith(f+'_') for f in ['thumb','index','middle','ring','pinky'])}
def pose(anim,t):
 local={b:u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False) for b in chain};w={};p=(0,0,0);q=u.Quat(0,0,0,1)
 for b in chain:
  v=local[b];p=add(p,rotate(q,xyz(v.translation)));q=q*v.rotation;w[b]=(p,q)
 return local,w
def bottom(p,q):
 z=rotate(inv(q),(0,0,1))
 return p[2]+min(v[0]*z[0]+v[1]*z[1]+v[2]*z[2] for v in vertices)
def floor_for(anim):
 return cfg['locomotion_floor_clearance_cm'] if anim.get_name() in ['A_CT_Idle','A_CT_MoveWalkForward'] else cfg['floor_clearance_cm']
def axis_quat(axis,degrees):
 a=math.radians(degrees)*.5;v=mul(unit(axis),math.sin(a));return u.Quat(*v,math.cos(a))

pitch_axis=rotate(grip.rotation,(1,0,0));roll_axis=rotate(grip.rotation,(0,-1,0))
def arm_solution(local,w,lift,hand_rotation):
 sp,sq=w['upperarm_r'];ep,eq=w['lowerarm_r'];hp,hq=w['hand_r']
 if lift<.0001:
  return {'upperarm_r':u.Quat(0,0,0,1),'lowerarm_r':u.Quat(0,0,0,1),'hand_r':normal(inv(eq)*hand_rotation*inv(local['hand_r'].rotation))}
 target=add(hp,(0,0,lift))
 upper=length(sub(ep,sp));lower=length(sub(hp,ep))
 # At full extension, retain target height and draw the hand slightly inward to remain reachable.
 delta=sub(target,sp);radius=upper+lower-.002
 if abs(delta[2])>=radius:return None
 horizontal=(delta[0],delta[1],0.);allowed=math.sqrt(max(0,radius*radius-delta[2]*delta[2]))
 if length(horizontal)>allowed:target=add(sp,add(mul(unit(horizontal),allowed),(0,0,delta[2])))
 direction=unit(sub(target,sp));distance=length(sub(target,sp))
 if not abs(upper-lower)+.001<distance<upper+lower-.001:return None
 pole=sub(sub(ep,sp),mul(direction,dot(sub(ep,sp),direction)))
 if length(pole)<.001:return None
 along=(upper*upper-lower*lower+distance*distance)/(2*distance)
 new_elbow=add(sp,add(mul(direction,along),mul(unit(pole),math.sqrt(max(0,upper*upper-along*along)))))
 upper_delta=fromto(sub(ep,sp),sub(new_elbow,sp));new_upper=upper_delta*sq
 lower_delta=fromto(rotate(upper_delta,sub(hp,ep)),sub(target,new_elbow));new_lower=lower_delta*upper_delta*eq
 parent=w[str(probe.get_parent_bone('upperarm_r'))][1]
 new_local={'upperarm_r':inv(parent)*new_upper,'lowerarm_r':inv(new_upper)*new_lower,'hand_r':inv(new_lower)*hand_rotation}
 return {b:normal(new_local[b]*inv(local[b].rotation)) for b in joints}

def contact_preserving_smooth(anim,unused,loop):
 # Share clearance between wrist orientation and a reachable hand lift in the original elbow plane.
 # Work in the moving hand frame, so a vertical swing does not flip a world-space correction axis.
 frames=round(anim.get_play_length()*60);floor=floor_for(anim)
 poses=[pose(anim,min(i/60,anim.get_play_length())) for i in range(frames+1)]
 choices=[]
 candidates=[(p,r,axis_quat(pitch_axis,p)*axis_quat(roll_axis,r)) for p in range(-45,46,15) for r in range(-60,61,15)]
 for local,w in poses:
  hp,hq=w['hand_r'];best=None
  if bottom(hp,hq)>=floor:choices.append((0.,0.));continue
  for pitch,roll,extra in candidates:
   desired=hq*extra;lift=max(0.,floor-bottom(hp,desired))
   if lift>cfg['max_hand_lift_cm']:continue
   q=arm_solution(local,w,lift,desired)
   if q is None:continue
   da={b:angle(q[b]) for b in joints}
   score=2*da['upperarm_r']**2+.5*da['lowerarm_r']**2+2*da['hand_r']**2+.4*(pitch*pitch+roll*roll)
   if best is None or score<best[0]:best=(score,pitch,roll)
  assert best is not None,(anim.get_name(),'no reachable arm solution')
  choices.append(best[1:])
 def smooth_parameter(i,column):
  radius=max(1,round(cfg['pose_smoothing_seconds']*60));total=0.;weight=0.
  for k in range(-radius,radius+1):
   j=(i+k)%frames if loop else max(0,min(frames,i+k));v=math.exp(-.5*(k/max(1,radius*.5))**2)
   total+=choices[j][column]*v;weight+=v
  return total/weight
 desired=[];lifts=[]
 for i,(_,w) in enumerate(poses):
  hp,hq=w['hand_r'];q=hq*axis_quat(pitch_axis,smooth_parameter(i,0))*axis_quat(roll_axis,smooth_parameter(i,1))
  desired.append(q);lifts.append(max(0.,floor-bottom(hp,q)))
 result=[]
 for i,(local,w) in enumerate(poses):
  lift=lifts[i]
  for k in range(-12,13):
   j=(i+k)%frames if loop else max(0,min(frames,i+k))
   lift=max(lift,lifts[j]-abs(k)*cfg['hand_lift_rate_cm_per_second']/60)
  sp=w['upperarm_r'][0];ep=w['lowerarm_r'][0];hp=w['hand_r'][0]
  lift=min(lift,max(0.,sp[2]+length(sub(ep,sp))+length(sub(hp,ep))-.003-hp[2]))
  assert lift<=cfg['max_hand_lift_cm'],(anim.get_name(),lift)
  if lift<.0001 and angle(desired[i]*inv(w['hand_r'][1]))<.001:q={b:u.Quat(0,0,0,1) for b in joints}
  else:q=arm_solution(local,w,lift,desired[i])
  assert q is not None,(anim.get_name(),i,'smoothed hand target unreachable')
  result.append(q)
 return result

try:
 suffixes=['Idle','MoveWalkForward','IdleRoar01','AttackSwingLow01','AttackSwingSmashDown01','AttackPowerStomp01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','Attack3SwingCombo','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd','MoveTurnLeft45','MoveTurnRight45','MoveTurnLeft90','MoveTurnRight90','MoveTurn180']
 if globals().get('repair_suffixes'):
  suffixes=globals()['repair_suffixes']
  previous=json.loads((out/'authoring.json').read_text())
  report['clips']=[row for row in previous['clips'] if row['suffix'] not in suffixes]
 for suffix in suffixes:
  a=u.load_asset(root+'/Animations/A_CT_'+suffix);path=dest+'/A_Repair_'+suffix
  b=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(a.get_path_name(),path)
  frames=round(a.get_play_length()*60);values=[];loop=suffix in ['Idle','MoveWalkForward','CriticalHitKneelLoop']
  continuous=contact_preserving_smooth(a,values,loop)
  tracks={name:[[],[],[]] for name in bones};peak={j:0. for j in joints};steps={j:0. for j in joints};prev={};yaw=[];lastyaw=0.
  for i in range(frames+1):
   t=min(i/60,a.get_play_length())
   rootpose=u.AnimationLibrary.get_bone_pose_for_time(a,'root',t,False)
   y=u.MathLibrary.quat_rotator(rootpose.rotation).yaw
   while y-lastyaw>180:y-=360
   while y-lastyaw< -180:y+=360
   yaw.append(y);lastyaw=y
   for name,track in tracks.items():
    v=u.AnimationLibrary.get_bone_pose_for_time(a,name,t,False)
    if name in joints:
     q=continuous[i][name]
     v.rotation=q*v.rotation;peak[name]=max(peak[name],angle(q))
     if name in prev:steps[name]=max(steps[name],angle(v.rotation*inv(prev[name])))
     prev[name]=v.rotation
    if name in fingers:v.rotation=fingers[name]
    if name=='root':v.translation=u.Vector();v.rotation=u.Quat(0,0,0,1)
    track[0].append(v.translation);track[1].append(v.rotation);track[2].append(v.scale3d)
  assert peak['upperarm_r']<=cfg['max_arm_swing_deg']+.01,(suffix,peak)
  assert peak['lowerarm_r']<=cfg['max_elbow_adjustment_deg'] and peak['hand_r']<=cfg['max_wrist_adjustment_deg'],(suffix,peak)
  ctl=b.controller;ctl.open_bracket('Bounded continuous arm repair from clean retarget')
  ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for name,track in tracks.items():assert ctl.set_bone_track_keys(name,*track)
  ctl.close_bracket();b.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));assert E.save_loaded_asset(b,False)
  assert peak['upperarm_r']<=cfg['max_arm_swing_deg']+.01,(suffix,peak)
  row={'suffix':suffix,'path':path,'peak_local_correction_deg':peak,'peak_step_deg_60hz':steps,'root_yaw':yaw,'duration':a.get_play_length()}
  report['clips'].append(row)
 report['result']='passed'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')

