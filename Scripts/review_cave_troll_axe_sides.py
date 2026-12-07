from pathlib import Path
import unreal as u
p=Path(u.Paths.project_dir()).resolve()/'Scripts/review_cave_troll_repair.py'
shots=[('AxeGetupSide','repair_side','CriticalHitKneelEnd',2.55),('AxeKneelSide','repair_side','CriticalHitKneelLoop',1.),('AxeSmashSide','repair_side','AttackSwingSmashDown01',1.93),('AxeSweepSide','repair_side','AttackSwingLow01',2.02)]
exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{'review_shots':shots})
