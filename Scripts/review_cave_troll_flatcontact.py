from pathlib import Path
import unreal as u
P=Path(u.Paths.project_dir()).resolve()
for name in ['author_cave_troll_axe_tip.py','preview_cave_troll_flatcontact.py']:
 p=P/'Scripts'/name;exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),{})
