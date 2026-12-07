"""Capture the actual PIE portrait after validating its studio lifecycle.
Exports SourceArt/Rogue/RogueStudioPortrait.png; does not import or change asset bindings.
Inspect the PNG, then run import_rogue_studio_portrait.py in a separate editor process.
"""
import runpy
from pathlib import Path
import unreal as u
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/validate_rogue_studios.py'))
