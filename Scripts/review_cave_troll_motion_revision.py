import unreal as u
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
for name in ['assemble_cave_troll_study_cycle.py','preview_cave_troll_motion_study.py']:
 p=P/'Scripts'/name;exec(compile(p.read_text(),str(p),'exec'),{})
