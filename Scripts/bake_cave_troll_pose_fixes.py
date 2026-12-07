import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
for name in ['author_cave_troll_attack_arcs.py','author_cave_troll_support.py','publish_cave_troll_support.py','verify_cave_troll_repair.py']:
 p=P/'Scripts'/name;exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),{})
