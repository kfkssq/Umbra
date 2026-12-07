import runpy,unreal as u
from pathlib import Path
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/smoke_forge_affixes.py'),init_globals={'report_folder':'ForgeCompact'})
