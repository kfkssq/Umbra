"""Apply the approved compact layout with a half-scale frame and render it in PIE."""
import unreal as u
import runpy

assert u.UmbraSkillEditorLibrary.compact_merchant_dialogue()
runpy.run_path(u.Paths.project_dir()+'Scripts/smoke_compact_dialogue.py')
