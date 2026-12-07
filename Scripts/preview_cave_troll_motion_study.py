import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();p=P/'Scripts/verify_cave_troll_motion_study.py';exec(compile(p.read_text(),str(p),'exec'),{})
assert json.loads((P/'Saved/TrollGolemImport/MotionStudy/study.json').read_text())['result']!='failed'
p=P/'Scripts/preview_cave_troll_grip_study.py';s=p.read_text();s=s[s.index("p=P/'Scripts/review_cave_troll_repair.py'"):]
s=s.replace("/'TrollGolemImport/GripStudy'","/'TrollGolemImport/MotionStudy'").replace("club.set_visibility(suffix=='GripIdle')","club.set_visibility(True)")
start=s.index('shots=[');end=s.index('\nexec(',start)
s=s[:start]+"shots=[('MotionSmashBefore','repair','AttackSwingSmashDown01',1.8),('MotionSmashContact','repair','AttackSwingSmashDown01',2.13),('MotionKneel','repair','CriticalHitKneelLoop',1.),('MotionKneelStart','repair','CriticalHitKneelStart',1.1),('MotionGetup','repair','CriticalHitKneelEnd',1.7),('MotionGetupLate','repair','CriticalHitKneelEnd',2.55)]"+s[end:]
exec(compile(s,'motion_preview','exec'),{'P':P,'u':u,'json':json})
