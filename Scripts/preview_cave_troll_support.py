import unreal as u
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();p=P/'Scripts/author_cave_troll_support.py';exec(compile(p.read_text(),str(p),'exec'),{})
p=P/'Scripts/review_cave_troll_repair.py';s=p.read_text().replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/Support'")
s=s.replace("path=next(row['path'] for row in manifest['clips'] if row['suffix']==suffix)","path='/Game/Enemies/CaveTroll/Boss/Support/A_Support_'+suffix")
shots=[('SupportKneel','repair','CriticalHitKneelLoop',1.),('SupportKneelSide','repair_side','CriticalHitKneelLoop',1.),('SupportStart','repair','CriticalHitKneelStart',1.2),('SupportGetupEarly','repair','CriticalHitKneelEnd',1.2),('SupportGetup','repair','CriticalHitKneelEnd',2.55)]
exec(compile(s,str(p),'exec'),{'review_shots':shots})
