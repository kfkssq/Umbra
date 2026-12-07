import unreal as u
from pathlib import Path
scripts=Path(u.Paths.project_dir()).resolve()/'Scripts'
for name in ['author_cave_troll_repair.py','author_cave_troll_attack_arcs.py','author_cave_troll_support.py','publish_cave_troll_support.py','validate_cave_troll_repair.py']:
 scope={'repair_suffixes':['Idle','MoveWalkForward','AttackPowerStomp01','MoveTurnLeft45','MoveTurnRight45','MoveTurnLeft90','MoveTurnRight90','MoveTurn180']} if name=='author_cave_troll_repair.py' else {}
 p=scripts/name;exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),scope)
