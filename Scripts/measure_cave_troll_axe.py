from pathlib import Path
import unreal as u
P=Path(u.Paths.project_dir()).resolve()
for name in ['prepare_cave_troll_axe.py','measure_cave_troll_plane.py']:
 p=P/'Scripts'/name;exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{})
