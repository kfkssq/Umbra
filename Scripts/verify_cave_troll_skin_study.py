"""Read back hand study and compare unchanged base bone lengths/weights."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
globals().update({k:v for k,v in ns.items() if k not in ['P','ns','report','out']})
skin=json.loads((P/'Saved/TrollGolemImport/SkinAudit/audit.json').read_text());study=json.loads((P/'Saved/TrollGolemImport/GripStudy/study.json').read_text());r={'checks':[],'measurements':[]}
def check(ok,label):assert ok,label;r['checks'].append(label)
for side in ['r','l']:
 for finger in ['thumb','index','middle','ring','pinky']:
  rows=[b for b in skin['bones'] if b['name'].startswith(finger+'_') and b['name'].endswith('_'+side)]
  check(len(rows)==3 and all(b['vertices']>0 for b in rows),'three weighted joints '+finger+'_'+side)
for name in ['upperarm_twist_01_r','lowerarm_twist_01_r']:
 b=next(b for b in skin['bones'] if b['name']==name);check(b['vertices']>0,'twist bone has skin influence '+name)
for row in study['clips']:
 a=u.load_asset(row['path']);check(a is not None,'saved study reloads '+row['mode'])
 for b in skin['bones']:
  if not b['name'].endswith('_r') or not b['name'].startswith(('thumb_','index_','middle_','ring_','pinky_','upperarm','lowerarm','hand')):continue
  v=u.AnimationLibrary.get_bone_pose_for_time(a,b['name'],1.,False)
  check((v.translation-u.Vector(*b['local']['p'])).length()<.01,'reference bone translation retained '+row['mode']+' '+b['name'])
g=study['grip'];grip=u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1))
vertices=[xyz(u.MathLibrary.transform_location(grip,v)) for v in mesh_vertices(weapon)]
ns.update(grip=grip,vertices=vertices)
for suffix,t in [('Idle',1.),('AttackSwingSmashDown01',2.13),('CriticalHitKneelLoop',1.)]:
 a=u.load_asset(root+'/Animations/A_CT_'+suffix);local,w=pose(a,t)
 r['measurements'].append(dict(clip=suffix,hand=w['hand_r'][0],shoulder=w['upperarm_r'][0],weapon_bottom=bottom(*w['hand_r'])))
r['result']='passed';(P/'Saved/TrollGolemImport/GripStudy/verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
