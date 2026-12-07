import unreal as u
from pathlib import Path
scripts=Path(u.Paths.project_dir()).resolve()/'Scripts'
p=scripts/'author_cave_troll_repair.py'
exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),{'repair_suffixes':['Idle','MoveWalkForward']})
for name in ['configure_cave_troll_repair.py','verify_cave_troll_repair.py','smoke_cave_troll_behavior.py']:
 p=scripts/name;exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{})
