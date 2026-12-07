"""Original kneel body/arms, with support-foot-only corrections. No global body offset."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};p=P/'Scripts/audit_cave_troll_feet.py'
exec(compile(p.read_text(),str(p),'exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','p','report']})
previous=json.loads((out/'authoring.json').read_text()) if (out/'authoring.json').exists() else {'clips':[]}
report={'clips':[]};assert json.loads((out/'audit.json').read_text())['result']=='passed'
def solve_leg(local,side,target):
 w=compose(local);upper,lower,end=['thigh_'+side,'calf_'+side,'foot_'+side];sp,sq=w[upper];ep,eq=w[lower];hp,hq=w[end]
 l1=length(sub(ep,sp));l2=length(sub(hp,ep));d=length(sub(target,sp))
 assert abs(l1-l2)+.01<d<(l1+l2)*.9999,('unreachable support foot',side,d,l1+l2)
 direction=unit(sub(target,sp));plane=unit(sub(sub(ep,sp),mul(direction,dot(sub(ep,sp),direction))))
 x=(l1*l1-l2*l2+d*d)/(2*d);elbow=add(sp,add(mul(direction,x),mul(plane,math.sqrt(max(0,l1*l1-x*x)))))
 dq=fromto(sub(ep,sp),sub(elbow,sp));uq=dq*sq;lq=fromto(rotate(dq,sub(hp,ep)),sub(target,elbow))*dq*eq
 parent=w[str(probe.get_parent_bone(upper))][1];local[upper].rotation=inv(parent)*uq;local[lower].rotation=inv(uq)*lq;local[end].rotation=inv(lq)*hq
try:
 for suffix in ['Idle','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
  source_path=(root+'/Animations/A_CT_' if suffix in ['CriticalHitKneelStart','CriticalHitKneelLoop'] else root+'/Boss/Playable/A_Playable_')+suffix
  source=u.load_asset(source_path);path=root+'/Boss/FootContact/A_Foot_'+suffix
  completed=next((r for r in previous['clips'] if r['suffix']==suffix),None)
  if completed and E.does_asset_exist(path):report['clips'].append(completed);continue
  target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source_path,path);frames=round(source.get_play_length()*60)
  sides=['r','l'] if suffix=='Idle' else ['l'];changed=[stem+'_'+side for side in sides for stem in ['thigh','calf','foot']];tracks={b:[[],[],[]] for b in bones};peak=0.;mins=[]
  for i in range(frames+1):
   t=min(i/60,source.get_play_length());local={b:u.AnimationLibrary.get_bone_pose_for_time(source,b,t,False) for b in bones};heights=soles(local)
   # CharacterMovement keeps the collision capsule about 2.15 world cm above
   # flat ground. Mesh scale is 2.5; retain 0.5 world cm sole clearance.
   model_target=(.5-2.15)/2.5
   for side in sides:
    dz=model_target-heights[side];peak=max(peak,abs(dz));w=compose(local);hp=w['foot_'+side][0];solve_leg(local,side,add(hp,(0,0,dz)))
   corrected=soles(local);mins.append(min(corrected[side] for side in sides))
   for b in bones:v=local[b];tracks[b][0].append(v.translation);tracks[b][1].append(v.rotation);tracks[b][2].append(v.scale3d)
  ctl=target.controller;ctl.open_bracket('Support-foot-only correction');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for b,track in tracks.items():assert ctl.set_bone_track_keys(b,*track)
  ctl.close_bracket();assert E.save_loaded_asset(target,False)
  # Readback proves shoulders, arms, fingers, pelvis and other tracks retain
  # the chosen source. KneelStart/Loop specifically use original retargets.
  for t in [0.,source.get_play_length()*.25,source.get_play_length()*.5,source.get_play_length()*.75,source.get_play_length()]:
   for b in bones:
    if b in changed:continue
    a=u.AnimationLibrary.get_bone_pose_for_time(target,b,t,False);v=u.AnimationLibrary.get_bone_pose_for_time(source,b,t,False)
    assert (a.translation-v.translation).length()<.01 and angle(normal(a.rotation*inv(v.rotation)))<.05,(suffix,b,'unrequested track changed',(a.translation-v.translation).length(),angle(normal(a.rotation*inv(v.rotation))))
  report['clips'].append(dict(suffix=suffix,path=path,source=source_path,changed_bones=changed,peak_foot_shift_cm=peak,sole_min_cm=min(mins),sole_max_cm=max(mins)))
 report['result']='passed'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
