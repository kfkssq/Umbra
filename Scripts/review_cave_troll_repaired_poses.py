from pathlib import Path
import unreal as u
script=Path(u.Paths.project_dir()).resolve()/'Scripts/review_cave_troll_repair.py'
shots=[('RepairIdle','repair','Idle',1.),('RepairKneel','repair','CriticalHitKneelLoop',1.),
 ('RepairKneelStart','repair','CriticalHitKneelStart',.87),('RepairKneelEnd','repair','CriticalHitKneelEnd',2.55),
 ('RepairSweep','repair','AttackSwingLow01',2.02),('RepairSmash','repair','AttackSwingSmashDown01',1.93),
 ('RepairDouble','repair','AttackSwingDoubleLow01',3.15),('RepairTriple','repair','Attack3SwingCombo',1.18),
 ('RepairGrip','repair_close','Idle',1.),('RepairSweepGrip','repair_close','AttackSwingLow01',2.02),
 ('RepairAlert','repair','IdleRestless',2.),('RepairSmashContact','repair','AttackSwingSmashDown01',2.13),
 ('RepairKneelSide','repair_side','CriticalHitKneelLoop',1.),('RepairGetupSupport','repair','CriticalHitKneelEnd',1.2)]
exec(compile(script.read_text(encoding='utf8'),str(script),'exec'),{'review_shots':shots})
