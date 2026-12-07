"""Solve axe-head contact with the existing kneel torso and unchanged grip/fingers."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),ns);globals().update({k:v for k,v in ns.items() if k not in ['P','ns','s','out','report']})
solve_code=s[s.index('def solve('):s.index('def twist_correction(')]
solve_code=solve_code.replace(" if globals().get('continuous_plane'):"," plane=rotate(axis_quat(direction,globals().get('pole_degrees',0)),plane)\n if globals().get('continuous_plane'):")
exec(compile(solve_code,'pole_solver','exec'),ns);solve=ns['solve']
out=P/'Saved/TrollGolemImport/FlatContact';out.mkdir(parents=True,exist_ok=True);report={}
def segment_distance(p,a,b):
 v=sub(b,a);t=max(0,min(1,dot(sub(p,a),v)/max(1e-8,dot(v,v))));return length(sub(p,add(a,mul(v,t))))
head_vertices=[xyz(u.MathLibrary.transform_location(grip,v)) for v in mesh_vertices(weapon) if v.y<-40]
def head_bottom(p,q):return p[2]+min(rotate(q,v)[2] for v in head_vertices)
try:
 source=u.load_asset(root+'/Boss/FootContact/A_Foot_CriticalHitKneelLoop');raw=original(source,1.);w=compose(raw);hp,hq=w['hand_r'];heading=rotate(hq*grip.rotation,(0,-1,0));pitch_axis=unit(cross(heading,(0,0,1)))
 (out/'axe-baseline.json').write_text(json.dumps(dict(hand=hp,heading=heading,head_bottom=head_bottom(hp,hq),weapon_bottom=bottom(hp,hq),wrist=angle(normal(raw['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q'])))),shoulder=w['upperarm_r'][0],elbow=w['lowerarm_r'][0]),indent=2))
 hand_points=[]
 for vertex in skin['vertices']:
  if sum(weight for index,weight in vertex['w'] if index in hand_indices)<.99:continue
  point=(0,0,0)
  for index,weight in vertex['w']:
   bone=skin_bones[index];ref=bone['world'];p,q=w[bone['name']];bp=rotate(inv(u.Quat(*ref['q'])),sub(vertex['p'],ref['p']));point=add(point,mul(add(p,rotate(q,bp)),weight))
  hand_points.append(rotate(inv(hq),sub(point,hp)))
 rejects={};best_rejected=[]
 legs=[(w['thigh_'+side][0],w['calf_'+side][0],20.) for side in ['r','l']]+[(w['calf_'+side][0],w['foot_'+side][0],16.) for side in ['r','l']];candidates=[]
 for pitch in range(0,66,5):
  for yaw in [-15,0,15]:
   desired=axis_quat((0,0,1),yaw)*axis_quat(pitch_axis,-pitch)*hq;z=-.5-head_bottom((0,0,0),desired)
   if bottom((0,0,z),desired)<-.6:continue
   if min(z+rotate(desired,p)[2] for p in hand_points)<-.5:continue
   for dx in [-32,-16,0,16,32]:
    for dy in [-32,-16,0,16,32]:
     for pole in [-90,-60,-30,0,30,60,90]:
      ns['pole_degrees']=pole
      goal=(hp[0]+dx,hp[1]+dy,z);local={k:u.Transform(location=v.translation,rotation=u.MathLibrary.quat_rotator(v.rotation),scale=v.scale3d) for k,v in raw.items()};elbow=solve(local,goal,desired)
      if elbow is None:continue
      wrist=angle(normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q']))));shoulder_delta=angle(normal(local['upperarm_r'].rotation*inv(raw['upperarm_r'].rotation)))
      best_rejected.append(dict(wrist=wrist,shoulder=shoulder_delta,pitch=pitch,yaw=yaw,goal=goal,elbow=elbow))
      if wrist>35 or shoulder_delta>55 or not 70<elbow<155:continue
      clearance=min(segment_distance(add(goal,rotate(desired,p)),a,b)-radius for p in vertices[::16] for a,b,radius in legs)
      if clearance<0:continue
      score=wrist*wrist+shoulder_delta*shoulder_delta+.5*length(sub(goal,hp))**2+.2*yaw*yaw
      candidates.append((score,local,dict(pitch=pitch,yaw=yaw,pole=pole,goal=goal,elbow=elbow,wrist=wrist,shoulder_delta=shoulder_delta,leg_clearance=clearance)))
 (out/'axe-diagnostics.json').write_text(json.dumps(sorted(best_rejected,key=lambda x:x['wrist']+x['shoulder'])[:30],indent=2))
 assert candidates,'No safe head-contact candidate without changing torso; keep current animation active'
 _,local,metrics=min(candidates,key=lambda row:row[0]);twist_correction(local,raw)
 path=folder+'/A_Study_AxeTipContact';asset=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
 ctl=asset.controller;ctl.open_bracket('Axe tip contact static candidate');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=60))
 for b,v in local.items():assert ctl.set_bone_track_keys(b,[v.translation]*61,[v.rotation]*61,[v.scale3d]*61)
 ctl.close_bracket();assert E.save_loaded_asset(asset,False)
 report=dict(result='authored_pending_review',path=path,metrics=metrics,head_bottom=head_bottom(*compose(local)['hand_r']),body_changed=False)
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'axe-tip.json').write_text(json.dumps(report,indent=2),encoding='utf8')



