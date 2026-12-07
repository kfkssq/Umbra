"""Isolated hand study: source weights preserved, no BP/default-map publication."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
globals().update({k:v for k,v in ns.items() if k not in ['P','ns','report','out']})
out=P/'Saved/TrollGolemImport/GripStudy';out.mkdir(parents=True,exist_ok=True)
skin=json.loads((P/'Saved/TrollGolemImport/SkinAudit/audit.json').read_text());ref={b['name']:b for b in skin['bones']}
folder='/Game/Enemies/CaveTroll/Boss/Study';report={'clips':[],'fingers':[]}
finger_names=[n for n in bones if n.endswith('_r') and n.startswith(('thumb_','index_','middle_','ring_','pinky_'))]
pose={}
for name in finger_names:
 raw=u.AnimationLibrary.get_bone_pose_for_time(idle,name,1.,False).rotation;rq=u.Quat(*ref[name]['local']['q'])
 # Start from the authored hand pose and release excessive closure; validate on
 # actual skinned surface before making this the shared grip pose.
 factor={'thumb':.9,'index':.82,'middle':.82,'ring':.78,'pinky':.75}[name.split('_')[0]]
 pose[name]=normal(fraction(normal(raw*inv(rq)),factor)*rq)
 report['fingers'].append(dict(name=name,weighted_vertices=ref[name]['vertices'],source_delta=angle(normal(raw*inv(rq))),closure_factor=factor))
g=json.loads((P/'Scripts/CaveTrollGrip.json').read_text());q=u.MathLibrary.conv_rotator_to_quaternion(u.Rotator(**g['rotation']))
point=u.Vector(-1,78,0);palm=u.Vector(*g['palm_center']);pos=palm-u.MathLibrary.quat_rotate_vector(q,point)
g.update(location=xyz(pos),model_grip_point=xyz(point),reference='Isolated study: original axe unit scale; shorter handle tail behind palm; source assets unchanged.')
report['grip']=g
for label,mode in [('GripIdle','grip'),('HandReference','reference'),('FingerIsolation','isolation')]:
 path=folder+'/A_Study_'+label;target=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(idle.get_path_name(),path)
 duration=10. if mode=='isolation' else idle.get_play_length();frames=round(duration*60);tracks={b:[[],[],[]] for b in bones}
 for i in range(frames+1):
  t=min(i/60,duration)
  for name,track in tracks.items():
   v=u.AnimationLibrary.get_bone_pose_for_time(idle,name,1. if mode!='grip' else min(t,idle.get_play_length()),False)
   if name in finger_names:
    rq=u.Quat(*ref[name]['local']['q'])
    if mode=='grip':v.rotation=pose[name]
    elif mode=='reference':v.rotation=rq
    else:
     finger=['thumb','index','middle','ring','pinky'][min(4,int(t/2))];w=math.sin(math.pi*(t%2)/2)**2 if name.startswith(finger+'_') else 0.
     v.rotation=normal(fraction(normal(pose[name]*inv(rq)),w)*rq)
   if name=='root':v.translation=u.Vector();v.rotation=u.Quat(0,0,0,1)
   track[0].append(v.translation);track[1].append(v.rotation);track[2].append(v.scale3d)
  
 ctl=target.controller;ctl.open_bracket('Isolated anatomical hand study');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
 for name,track in tracks.items():assert ctl.set_bone_track_keys(name,*track)
 ctl.close_bracket();assert E.save_loaded_asset(target,False)
 report['clips'].append(dict(path=path,mode=mode,duration=duration))
(out/'study.json').write_text(json.dumps(report,indent=2),encoding='utf8')
