"""Compatibility entry point: preserve hand-authored Greystone-derived Rogue studios.
Use configure_rogue_studios.py -ResetRogueStudios only for an explicit staging reset.
Static portrait capture is separate: capture_rogue_studio_portrait.py (real RHI).
"""
import runpy
from pathlib import Path
import unreal as u
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/configure_rogue_studios.py'))
