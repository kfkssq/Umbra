"""Accepted retarget style: retain body motion, bound wrist folds, no contact IK."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
out=P/'Saved/TrollGolemImport/Playable';out.mkdir(parents=True,exist_ok=True);report={'clips':[]}
try:
 rows=json.loads((P/'Saved/TrollGolemImport/Repair/authoring.json').read_text())['clips']
 studies=['AttackSwingSmashDown01','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']
 for row in rows:
  suffix=row['suffix'];source=u.load_asset(folder+'/A_Study_'+suffix if suffix in studies else row['path']);assert source
  path=root+'/Boss/Playable/A_Playable_'+suffix
  target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  frames=round(source.get_play_length()*60);tracks={};maximum=0.
  for side in ['r','l']:
   names=['lowerarm_'+side,'hand_'+side,'lowerarm_twist_01_'+side];tracks.update({b:[[],[],[]] for b in names})
   for i in range(frames+1):
    t=min(i/60,source.get_play_length());v={b:u.AnimationLibrary.get_bone_pose_for_time(source,b,t,False) for b in names};lower,hand,helper=names
    rq=u.Quat(*reference[hand]['q']);delta=normal(v[hand].rotation*inv(rq));axis=unit(xyz(v[hand].translation));axial=dot((delta.x,delta.y,delta.z),axis)
    if axial*axial+delta.w*delta.w>1e-8:
     twist=normal(u.Quat(*mul(axis,axial),delta.w))
     v[lower].rotation=v[lower].rotation*twist;v[hand].rotation=inv(twist)*v[hand].rotation
    delta=normal(v[hand].rotation*inv(rq));v[hand].rotation=limit(delta,35.)*rq
    v[helper].rotation=u.Quat(*reference[helper]['q'])
    maximum=max(maximum,angle(normal(v[hand].rotation*inv(rq))))
    for b,tr in v.items():tracks[b][0].append(tr.translation);tracks[b][1].append(tr.rotation);tracks[b][2].append(tr.scale3d)
  ctl=target.controller;ctl.open_bracket('Retarget baseline with bounded wrist swing');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for b,track in tracks.items():assert ctl.set_bone_track_keys(b,*track)
  ctl.close_bracket();assert E.save_loaded_asset(target,False)
  report['clips'].append(dict(suffix=suffix,path=path,source=source.get_path_name(),wrist_max=maximum))
 report.update(result='passed',wrist_limit=35.,grip=json.loads((P/'Saved/TrollGolemImport/GripStudy/study.json').read_text())['grip'])
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
