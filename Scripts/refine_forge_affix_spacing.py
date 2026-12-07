"""Apply the versioned spacing calibration through the editor authoring API."""
import unreal as u
try:
    assert u.UmbraSkillEditorLibrary.configure_forge_affix_comparison()
finally:
    u.SystemLibrary.quit_editor()
