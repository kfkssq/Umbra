"""Merge pose-specific support clips into the active animation manifest."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
globals().update({k:v for k,v in ns.items() if k not in ['P','ns','report','out']})
manifest=P/'Saved/TrollGolemImport/Repair/authoring.json';report=json.loads(manifest.read_text())
support=json.loads((P/'Saved/TrollGolemImport/Support/authoring.json').read_text())
assert report['result']=='passed' and support['result']=='passed'
names={r['suffix'] for r in support['clips']}|{'IdleRoar01'}
report['clips']=[r for r in report['clips'] if r['suffix'] not in names]
for row in support['clips']:
 a=u.load_asset(row['path']);clean=u.load_asset(root+'/Animations/A_CT_'+row['suffix']);peak={j:0. for j in joints};steps=dict(peak);previous={}
 for i in range(round(a.get_play_length()*60)+1):
  t=min(i/60,a.get_play_length())
  for j in joints:
   q=u.AnimationLibrary.get_bone_pose_for_time(a,j,t,False).rotation;raw=u.AnimationLibrary.get_bone_pose_for_time(clean,j,t,False).rotation
   peak[j]=max(peak[j],angle(normal(q*inv(raw))))
   if j in previous:steps[j]=max(steps[j],angle(normal(q*inv(previous[j]))))
   previous[j]=q
 row.update(support_pose=True,peak_local_correction_deg=peak,peak_step_deg_60hz=steps,duration=a.get_play_length())
 report['clips'].append(row)
assert len(report['clips'])==17
manifest.write_text(json.dumps(report,indent=2),encoding='utf8')
