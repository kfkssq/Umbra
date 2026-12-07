"""Compatibility entry point: approved poison is now the baked production asset."""
import runpy, unreal as u
from pathlib import Path
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/configure_baked_poison.py'))
