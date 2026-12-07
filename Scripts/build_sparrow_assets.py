"""Run ordered Sparrow authoring steps in one matching-editor session."""
import runpy
from pathlib import Path
import unreal as u
scripts=Path(u.Paths.project_dir()).resolve()/'Scripts'
runpy.run_path(str(scripts/'configure_sparrow_character.py'))
runpy.run_path(str(scripts/'remove_rogue_legacy_capture.py'))
runpy.run_path(str(scripts/'retarget_sparrow_evade.py'))
runpy.run_path(str(scripts/'configure_sparrow_presentation.py'))
runpy.run_path(str(scripts/'finalize_sparrow_ui.py'))
runpy.run_path(str(scripts/'configure_rogue_previews.py'))
