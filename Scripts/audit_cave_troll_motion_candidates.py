import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={};exec((P/'Scripts/author_cave_troll_repair.py').read_text().split('\ntry:\n')[0],ns)
rows=[]
for s in ['IdleRoar01','IdleRoar02','IdleRestless','IdleLookingAround01','ChainedBreakFree','AttackSwingLow01','AttackSwingSmashDown01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','Attack3SwingCombo']:
 a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+s);samples=[]
 for i in range(round(a.get_play_length()*30)+1):
  t=min(i/30,a.get_play_length());_,w=ns['pose'](a,t);samples.append((ns['bottom'](*w['hand_r']),t))
 rows.append(dict(clip=s,duration=a.get_play_length(),minimum=min(samples),below_floor_fraction=sum(h<0 for h,t in samples)/len(samples)))
(P/'Saved/TrollGolemImport/Support/candidates.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
