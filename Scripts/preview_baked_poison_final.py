import runpy,unreal as u
from pathlib import Path
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/preview_baked_poison.py'),init_globals={'BAKED_ONLY':True})
