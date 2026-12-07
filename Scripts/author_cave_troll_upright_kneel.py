"""Body-first static kneel blockout. No hand-to-floor IK or bone scaling."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
out=P/'Saved/TrollGolemImport/UprightKneel';out.mkdir(parents=True,exist_ok=True);report={}
try:
 source=u.load_asset(root+'/Animations/A_CT_CriticalHitKneelLoop');raw=original(source,1.);standing=original(idle,1.);local=original(source,1.)
 rw=compose(raw);sw=compose(standing)
 # Rebuild the torso first. Keep kneeling pelvis/legs and align the first
 # spine's component-space orientation toward the standing torso.
 for b in ['spine_01','spine_02','spine_03','neck_01','head']:
  if b in standing:local[b].rotation=standing[b].rotation
 parent=compose(local)['pelvis'][1];local['spine_01'].rotation=inv(parent)*sw['spine_01'][1]
 # Use the mesh's authored arm bend and neutral wrist, not compressed source
 # kneel arm rotations. Both arms hang clear of the knees; the axe carries no load.
 for side in ['r','l']:
  for stem in ['clavicle','upperarm','lowerarm','hand','upperarm_twist_01','lowerarm_twist_01']:
   b=stem+'_'+side;local[b].rotation=u.Quat(*reference[b]['q'])
  w=compose(local);upper='upperarm_'+side;lower='lowerarm_'+side
  desired=unit((-.42 if side=='r' else .42,.18,-1.))
  dq=fromto(sub(w[lower][0],w[upper][0]),desired)
  pq=w[str(probe.get_parent_bone(upper))][1];local[upper].rotation=inv(pq)*dq*w[upper][1]
 for b,q in fingers.items():local[b].rotation=q
 # Rotate the whole relaxed right arm about its upper-arm axis to carry the
 # axe to the side. Wrist and elbow local rotations remain unchanged.
 base=local['upperarm_r'].rotation;best=None
 for roll in range(-180,181,5):
  local['upperarm_r'].rotation=base;w=compose(local);axis=unit(sub(w['lowerarm_r'][0],w['upperarm_r'][0]));pq=w[str(probe.get_parent_bone('upperarm_r'))][1]
  local['upperarm_r'].rotation=inv(pq)*axis_quat(axis,roll)*w['upperarm_r'][1]
  w=compose(local);hp,hq=w['hand_r'];height=bottom(hp,hq);shaft=rotate(hq*grip.rotation,(0,-1,0))
  head=add(hp,rotate(hq,xyz(u.MathLibrary.transform_location(grip,u.Vector(0,-90,0)))))
  if height<3 or hp[0]>w['upperarm_r'][0][0]+5 or head[0]>hp[0]+10:continue
  score=abs(shaft[2])*150+abs(roll)*.12+abs(height-10)*.3
  if best is None or score<best[0]:best=(score,local['upperarm_r'].rotation,roll,height)
 assert best,'No relaxed carry pose clears floor; revise torso/arm blockout'
 local['upperarm_r'].rotation=best[1];w=compose(local)
 path=folder+'/A_Study_UprightKneel';a=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
 c=a.controller;c.open_bracket('Body-first upright kneel blockout');c.set_frame_rate(u.FrameRate(numerator=60,denominator=1));c.set_number_of_frames(u.FrameNumber(value=60))
 for b,v in local.items():assert c.set_bone_track_keys(b,[v.translation]*61,[v.rotation]*61,[v.scale3d]*61)
 c.close_bracket();assert E.save_loaded_asset(a,False)
 metrics={}
 for side in ['r','l']:
  shoulder=w['upperarm_'+side][0];elbow=w['lowerarm_'+side][0];hand=w['hand_'+side][0]
  metrics[side]=dict(shoulder_before=rw['upperarm_'+side][0],shoulder_after=shoulder,elbow_angle=math.degrees(math.acos(max(-1,min(1,dot(unit(sub(shoulder,elbow)),unit(sub(hand,elbow))))))),wrist_from_bind=angle(normal(local['hand_'+side].rotation*inv(u.Quat(*reference['hand_'+side]['q'])))))
 report=dict(result='passed',path=path,arms=metrics,weapon_min_cm=best[3],upperarm_roll=best[2],scope='Static review pose only; no ground support, IK, scale or source mesh changes')
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')

