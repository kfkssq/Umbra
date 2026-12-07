"""Preserve wrist articulation; distribute continuous arc clearance over shoulder and elbow."""
from pathlib import Path
import unreal as u
P=Path(u.Paths.project_dir()).resolve();p=P/'Scripts/author_cave_troll_repair.py';s=p.read_text();start=s.index('def contact_preserving_smooth(');end=s.index('\ntry:\n',start)
replacement='''def contact_preserving_smooth(anim,unused,loop):
 frames=round(anim.get_play_length()*60);poses=[pose(anim,min(i/60,anim.get_play_length())) for i in range(frames+1)];raw=[];floor=2.
 def height(w,q):
  sp=w['upperarm_r'][0];ep=w['lowerarm_r'][0];hp,hq=w['hand_r'];bend=fraction(q,.5)
  return bottom(add(add(sp,rotate(q,sub(ep,sp))),rotate(q*bend,sub(hp,ep))),q*bend*hq)
 for local,w in poses:
  hp,hq=w['hand_r'];sp=w['upperarm_r'][0]
  if bottom(hp,hq)>=floor:raw.append(u.Quat(0,0,0,1));continue
  point=min((add(hp,rotate(hq,v)) for v in vertices),key=lambda v:v[2]);axis=unit(cross(sub(point,sp),(0,0,1)))
  if 'SmashDown' in anim.get_name() and raw and angle(raw[-1])>.1:axis=unit((raw[-1].x,raw[-1].y,raw[-1].z))
  options=[]
  for turn in [0,45,-45,90,-90,135,-135,180]:
   candidate=rotate(axis_quat((0,0,1),turn),axis)
   for degree in range(1,41):
    if height(w,axis_quat(candidate,degree))>=floor:
     options.append((degree,candidate));break
   if options and turn==0:break
  assert options,(anim.get_name(),len(raw),bottom(hp,hq),'needs a separate strike pose')
  high,axis=min(options,key=lambda v:v[0])
  low=0.
  for _ in range(15):
   mid=(low+high)/2
   if height(w,axis_quat(axis,mid))<floor:low=mid
   else:high=mid
  raw.append(axis_quat(axis,high))
 smooth=[]
 for i,(_,w) in enumerate(poses):
  total=[0.,0.,0.,0.]
  for k in range(-6,7):
   j=max(0,min(frames,i+k));q=raw[j];v=math.exp(-.5*(k/3)**2)
   for n,x in enumerate([q.x,q.y,q.z,q.w]):total[n]+=x*v
  q=normal(u.Quat(*total));a=angle(q)
  if height(w,q)<floor and a>.0001:
   low=1.;valid=[degree/a for degree in range(math.ceil(a),41) if height(w,fraction(q,degree/a))>=floor]
   if not valid:q=raw[i];a=angle(q);valid=[1.]
   high=valid[0]
   for _ in range(14):
    mid=(low+high)/2
    if height(w,fraction(q,mid))<floor:low=mid
    else:high=mid
   q=fraction(q,high)
  smooth.append(q)
 result=[]
 for i,(local,w) in enumerate(poses):
  q=smooth[i];a=angle(q);degree=a
  # Do not extrapolate a rotation beyond its safe contact solution: the axe
  # heel becomes the lowest point after the head has cleared the floor.
  parent=w[str(probe.get_parent_bone('upperarm_r'))][1]
  uq=w['upperarm_r'][1]
  result.append({'upperarm_r':inv(parent)*q*parent,'lowerarm_r':inv(uq)*fraction(q,.5)*uq,'hand_r':u.Quat(0,0,0,1)})
 if 'SmashDown' in anim.get_name():
  (out/'smash-diagnostic.json').write_text(json.dumps([dict(t=i/60,root=xyz(poses[i][0]['root'].translation),raw=[raw[i].x,raw[i].y,raw[i].z,raw[i].w],smooth=[smooth[i].x,smooth[i].y,smooth[i].z,smooth[i].w],height=height(poses[i][1],smooth[i])) for i in range(frames+1)],indent=2))
 return result
'''
s=s[:start]+replacement+s[end:]
exec(compile(s,str(p),'exec'),{'repair_suffixes':['IdleRestless','AttackSwingLow01','AttackSwingSmashDown01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','Attack3SwingCombo']})

