"""Connect reviewed contact blocks into isolated motion candidates; never publish to AI."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={}
code=(P/'Scripts/author_cave_troll_contact_study.py').read_text();exec(compile(code[:code.index('\ntry:\n')],'contact_helpers','exec'),scope)
globals().update({k:v for k,v in scope.items() if k not in ['P','scope','code','report','out']})
out=P/'Saved/TrollGolemImport/MotionStudy';out.mkdir(parents=True,exist_ok=True);report={'clips':[]}
keys=json.loads((P/'Saved/TrollGolemImport/ContactStudy/study.json').read_text());assert keys['result']=='passed'
keys={r['label']:r for r in keys['poses']};loop_source=u.load_asset(root+'/Animations/A_CT_CriticalHitKneelLoop')
stand=compose(original(idle,0.))['pelvis'][0][2];low=compose(original(loop_source,1.))['pelvis'][0][2]
keypose=u.load_asset(keys['KneelContact']['path']);anchor,anchor_q=compose(original(keypose,0.))['hand_r']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def blendq(a,b,w):return normal(fraction(normal(b*inv(a)),w)*a)
try:
 for suffix in ['AttackSwingSmashDown01','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
  source=u.load_asset(root+'/Animations/A_CT_'+suffix);frames=round(source.get_play_length()*60);tracks={b:[[],[],[]] for b in bones};previous={};steps={b:0. for b in joints};dev=dict(steps);min_weapon=1e9;min_hand=1e9;max_target_error=0.;min_weapon_time=0.;samples=[]
  solve.__globals__.update(continuous_plane=True,plane_previous=None)
  for i in range(frames+1):
   t=min(i/60,source.get_play_length());raw=original(source,t);rw=compose(raw);hp,hq=rw['hand_r'];local=original(source,t)
   if suffix.startswith('Attack'):
    weight=smooth((t-.3)/1.)*(1-smooth((t-3.)/1.));settings=keys['SmashContact']['metrics'];heading=rotate(hq*grip.rotation,(0,-1,0));axis=unit(cross(heading,(0,0,1)))
    desired=axis_quat(axis,-settings['roll']*weight)*hq;goal=add(hp,(settings['dx']*weight,settings['dy']*weight,0))
   else:
    weight=1. if suffix.endswith('Loop') else max(0,min(1,(stand-rw['pelvis'][0][2])/(stand-low)))
    settings=keys['KneelContact']['metrics'];desired=blendq(hq,anchor_q,weight);goal=add(mul(hp,1-weight),mul(anchor,weight))
   for b,f in [('spine_01',.5),('spine_02',.3),('spine_03',.2)]:
    w=compose(local);pq=w[str(probe.get_parent_bone(b))][1];local[b].rotation=inv(pq)*axis_quat((1,0,0),settings['extension']*weight*f)*pq*local[b].rotation
   body_hand,body_q=compose(local)['hand_r']
   if suffix.startswith('Attack'):
    contact=smooth((t-1.65)/.3)*(1-smooth((t-2.7)/.5))
    goal=add(mul(body_hand,1-contact),mul(goal,contact));desired=blendq(body_q,desired,contact)
   else:
    contact=weight**3;goal=add(mul(body_hand,1-contact),mul(anchor,contact));desired=blendq(body_q,anchor_q,contact)
   samples.append((local,raw,goal,desired))
  # Build a reachable weapon path before solving bones. Preserve contact height
  # and draw the arm inward horizontally; never truncate a 3D target after IK.
  planned=[]
  for local,raw,goal,desired in samples:
   w=compose(local);sp=w['upperarm_r'][0];radius=(length(sub(w['lowerarm_r'][0],sp))+length(sub(w['hand_r'][0],w['lowerarm_r'][0])))*.94
   z=max(goal[2],sp[2]-radius*.98,.8-bottom((0,0,0),desired),.2-min(rotate(desired,p)[2] for p in hand_surface))
   assert abs(z-sp[2])<radius,(suffix,'weapon orientation requires unreachable vertical target',z,sp)
   planar=(goal[0]-sp[0],goal[1]-sp[1],0);allowed=math.sqrt(radius*radius-(z-sp[2])**2)
   fitted=add(sp,add(mul(unit(planar),min(length(planar),allowed)),(0,0,z-sp[2])))
   max_target_error=max(max_target_error,length(sub(fitted,goal)));planned.append((fitted,desired))
  for i,(local,raw,unused_goal,unused_q) in enumerate(samples):
   t=min(i/60,source.get_play_length());weights=[(max(0,min(frames,i+k)),math.exp(-.5*(k/3.)**2)) for k in range(-9,10)]
   total=sum(v for _,v in weights);goal=(0,0,0);desired=planned[i][1]
   for j,v in weights:goal=add(goal,mul(planned[j][0],v/total))
   # Quaternion weighted mean in a common hemisphere avoids pole/sign flips.
   qs=[0.,0.,0.,0.];base=desired
   for j,v in weights:
    q=planned[j][1];sign=1 if q.x*base.x+q.y*base.y+q.z*base.z+q.w*base.w>=0 else -1
    for k,c in enumerate([q.x,q.y,q.z,q.w]):qs[k]+=c*v*sign/total
   desired=normal(u.Quat(*qs));clearance=max(.8-bottom(goal,desired),.2-min(goal[2]+rotate(desired,p)[2] for p in hand_surface),0.)
   goal=add(goal,(0,0,clearance));w=compose(local);sp=w['upperarm_r'][0];radius=(length(sub(w['lowerarm_r'][0],sp))+length(sub(w['hand_r'][0],w['lowerarm_r'][0])))*.97
   dz=goal[2]-sp[2];assert abs(dz)<radius,(suffix,t,'smoothed vertical goal unreachable')
   planar=(goal[0]-sp[0],goal[1]-sp[1],0);allowed=math.sqrt(radius*radius-dz*dz)
   goal=add(sp,add(mul(unit(planar),min(length(planar),allowed)),(0,0,dz)))
   assert solve(local,goal,desired) is not None,(suffix,t)
   # Contact orientation must yield to this creature's wrist range. Re-plan
   # the rigid weapon together with the arm instead of hiding a 90-degree bend.
   wrist_reference=u.Quat(*reference['hand_r']['q']);wrist_limit=35.
   for iteration in range(12):
    delta=normal(local['hand_r'].rotation*inv(wrist_reference))
    if angle(delta)<=wrist_limit+.05:break
    w=compose(local);desired=w['lowerarm_r'][1]*limit(delta,wrist_limit)*wrist_reference
    clearance=max(.8-bottom(goal,desired),.2-min(goal[2]+rotate(desired,p)[2] for p in hand_surface),0.)
    goal=add(goal,(0,0,clearance));dz=goal[2]-sp[2]
    assert abs(dz)<radius,(suffix,t,'bounded wrist needs body-path revision')
    planar=(goal[0]-sp[0],goal[1]-sp[1],0);allowed=math.sqrt(radius*radius-dz*dz)
    goal=add(sp,add(mul(unit(planar),min(length(planar),allowed)),(0,0,dz)))
    assert solve(local,goal,desired) is not None,(suffix,t,iteration)
   assert angle(normal(local['hand_r'].rotation*inv(wrist_reference)))<wrist_limit+.1,(suffix,t,'wrist did not converge')
   twist_correction(local,raw)
   for b,q in fingers.items():local[b].rotation=q
   w=compose(local);height=bottom(*w['hand_r'])
   if height<min_weapon:min_weapon=height;min_weapon_time=t
   min_hand=min(min_hand,min(w['hand_r'][0][2]+rotate(w['hand_r'][1],p)[2] for p in hand_surface))
   for b in joints:
    q=local[b].rotation;dev[b]=max(dev[b],angle(normal(q*inv(raw[b].rotation))))
    if b in previous:steps[b]=max(steps[b],angle(normal(q*inv(previous[b]))))
    previous[b]=q
   for b,v in local.items():tracks[b][0].append(v.translation);tracks[b][1].append(v.rotation);tracks[b][2].append(v.scale3d)
  path=folder+'/A_Study_'+suffix;target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  ctl=target.controller;ctl.open_bracket('Isolated contact motion study');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for b,track in tracks.items():assert ctl.set_bone_track_keys(b,*track)
  ctl.close_bracket();target.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));assert E.save_loaded_asset(target,False)
  report['clips'].append(dict(suffix=suffix,path=path,duration=source.get_play_length(),max_step=steps,max_deviation=dev,min_weapon=min_weapon,min_weapon_time=min_weapon_time,min_hand=min_hand,max_planned_target_adjustment_cm=max_target_error,wrist_limit_degrees=35.))
 report['result']='authored_pending_review'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'study.json').write_text(json.dumps(report,indent=2),encoding='utf8')
