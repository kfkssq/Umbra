import runpy,unreal as u
from pathlib import Path
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts'/'smoke_forge_polish.py'),init_globals={'report_folder':'ForgeShared'})
