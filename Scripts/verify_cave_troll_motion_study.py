"""Read saved candidate tracks; report anatomy/continuity without declaring art acceptance."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={}
s=(P/'Scripts/author_cave_troll_contact_study.py').read_text();exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope)
globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
report={'clips':[]}
for suffix in ['AttackSwingSmashDown01','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
 a=u.load_asset(folder+'/A_Study_'+suffix);last={};maxstep={b:[0.,0.] for b in joints};wrist=[0.,0.];minz=1e9
 for i in range(round(a.get_play_length()*120)+1):
  t=min(i/120,a.get_play_length());local=original(a,t);w=compose(local);minz=min(minz,bottom(*w['hand_r']))
  v=angle(normal(local['hand_r'].rotation*inv(u.Quat(*reference['hand_r']['q']))))
  if v>wrist[0]:wrist=[v,t]
  for b in joints:
   q=local[b].rotation
   if b in last:
    d=angle(normal(q*inv(last[b])))
    if d>maxstep[b][0]:maxstep[b]=[d,t]
   last[b]=q
 report['clips'].append(dict(suffix=suffix,wrist_from_bind_degrees_time=wrist,max_step_degrees_time_120hz=maxstep,weapon_min_cm=minz))
report['result']='measured_not_visual_acceptance'
(P/'Saved/TrollGolemImport/MotionStudy/verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
