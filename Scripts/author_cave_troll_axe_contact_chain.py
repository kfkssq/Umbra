"""Keep the original kneel body; bake the reviewed right-arm axe contact and transitions."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={}
src=(P/'Scripts/author_cave_troll_axe_tip.py').read_text(encoding='utf-8-sig')
exec(compile(src[:src.index('\ntry:\n')],'axe_helpers','exec'),scope)
globals().update({k:v for k,v in scope.items() if k not in ['P','scope','src','report']})
report={'clips':[]};changed=['upperarm_r','lowerarm_r','hand_r','upperarm_twist_01_r','lowerarm_twist_01_r']
def copy_pose(raw):return {k:u.Transform(location=v.translation,rotation=u.MathLibrary.quat_rotator(v.rotation),scale=v.scale3d) for k,v in raw.items()}
def smooth(v):v=max(0,min(1,v));return v*v*(3-2*v)
try:
 study=json.loads((out/'axe-tip.json').read_text());assert study['result']=='authored_pending_review'
 m=study['metrics'];ns['pole_degrees']=m['pole']
 source=u.load_asset(root+'/Boss/FootContact/A_Foot_CriticalHitKneelLoop');base=compose(original(source,1.))['hand_r'][0]
 offset=(m['goal'][0]-base[0],m['goal'][1]-base[1],0.)
 frames=round(source.get_play_length()*60);loop=[];loop_metrics=[]
 for i in range(frames+1):
  raw=original(source,min(i/60,source.get_play_length()));local=copy_pose(raw);hp,hq=compose(raw)['hand_r'];heading=rotate(hq*grip.rotation,(0,-1,0))
  desired=axis_quat((0,0,1),m['yaw'])*axis_quat(unit(cross(heading,(0,0,1))),-m['pitch'])*hq
  goal=(hp[0]+offset[0],hp[1]+offset[1],-.5-head_bottom((0,0,0),desired))
  elbow=solve(local,goal,desired);assert elbow is not None and 65<elbow<155
  twist_correction(local,raw);w=compose(local);p,q=w['hand_r'];wrist=angle(normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q']))))
  assert wrist<40,(i,wrist)
  assert abs(head_bottom(p,q)+.5)<.05 and bottom(p,q)>-.65
  legs=[(w['thigh_'+side][0],w['calf_'+side][0],20.) for side in ['r','l']]+[(w['calf_'+side][0],w['foot_'+side][0],16.) for side in ['r','l']]
  clearance=min(segment_distance(add(p,rotate(q,v)),a,b)-radius for v in vertices[::16] for a,b,radius in legs)
  assert clearance>0,(i,clearance)
  loop.append(local);loop_metrics.append(dict(t=i/60,head=head_bottom(p,q),wrist=wrist,elbow=elbow,leg_clearance=clearance))
 for suffix in ['CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
  source=u.load_asset(root+'/Boss/FootContact/A_Foot_'+suffix);duration=source.get_play_length();frames=round(duration*60);tracks={b:[[],[],[]] for b in bones};metrics=[];poses=[]
  for i in range(frames+1):
   t=min(i/60,duration);raw={b:u.AnimationLibrary.get_bone_pose_for_time(source,b,t,False) for b in bones};local=copy_pose(raw)
   if suffix.endswith('Loop'):local=loop[i]
   else:
    start=suffix.endswith('Start');weight=smooth((t-(duration-.8))/.8) if start else 1-smooth(t/.8);anchor=loop[0] if start else loop[-1]
    for b in changed:local[b].rotation=fraction(normal(anchor[b].rotation*inv(raw[b].rotation)),weight)*raw[b].rotation
    if not start and weight>.0001:
     # The retained get-up torso differs from the original kneel torso.
     # Blend the hand in component space so local arm blending cannot pop
     # the axe upward at the boundary or push its head through the floor.
     rw=compose(raw);aw=compose(anchor);hp,hq=rw['hand_r'];ap,aq=aw['hand_r']
     goal=add(mul(hp,1-weight),mul(ap,weight));desired=fraction(normal(aq*inv(hq)),weight)*hq
     goal=(goal[0],goal[1],max(goal[2],-.5-head_bottom((0,0,0),desired)))
     endns=ns.copy();endns['pole_degrees']=0.;endns['target_elbow']=add(mul(rw['lowerarm_r'][0],1-weight),mul(aw['lowerarm_r'][0],weight))
     code=solve_code.replace("plane=sub(sub(ep,sp),mul(direction,dot(sub(ep,sp),direction)))","plane=sub(sub(globals()['target_elbow'],sp),mul(direction,dot(sub(globals()['target_elbow'],sp),direction)))")
     exec(compile(code,'getup_world_solver','exec'),endns)
     local=copy_pose(raw);elbow=endns['solve'](local,goal,desired)
     assert elbow is not None,('Getup contact unreachable',t,goal,rw['upperarm_r'][0])
     twist_correction(local,raw)
   p,q=compose(local)['hand_r'];metrics.append(dict(t=t,head=head_bottom(p,q),weapon=bottom(p,q)))
   poses.append(local)
   for b,v in local.items():tracks[b][0].append(v.translation);tracks[b][1].append(v.rotation);tracks[b][2].append(v.scale3d)
  path=root+'/Boss/FlatContact/A_Flat_'+suffix;asset=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  ctl=asset.controller;ctl.open_bracket('Reviewed axe-head contact with original kneel body');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for b,track in tracks.items():assert ctl.set_bone_track_keys(b,*track)
  ctl.close_bracket();assert E.save_loaded_asset(asset,False)
  for t in [0.,duration*.25,duration*.5,duration*.75,duration]:
   for b in bones:
    if b in changed:continue
    a=u.AnimationLibrary.get_bone_pose_for_time(asset,b,t,False);v=u.AnimationLibrary.get_bone_pose_for_time(source,b,t,False)
    assert (a.translation-v.translation).length()<.01 and angle(normal(a.rotation*inv(v.rotation)))<.05,(suffix,b,'non-arm track changed')
  peak=max(angle(normal(poses[i][b].rotation*inv(poses[i-1][b].rotation))) for i in range(1,len(poses)) for b in changed)
  report['clips'].append(dict(suffix=suffix,path=path,source=source.get_path_name(),changed_bones=changed,duration=duration,max_arm_step_degrees=peak,metrics=metrics))
 report.update(result='authored_pending_review',loop_metrics=loop_metrics,transition_seconds=.8)
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'axe-chain.json').write_text(json.dumps(report,indent=2),encoding='utf8')
