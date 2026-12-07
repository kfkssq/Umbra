"""Author the player status WBP beside the portrait, above the skill bar; no PIE."""
import unreal as u

# Complete removal of the former enemy status label's Blueprint variable metadata.
if not u.UmbraSkillEditorLibrary.configure_burning_status_ui():
    raise RuntimeError('Could not save enemy status label metadata cleanup')
if not u.UmbraSkillEditorLibrary.configure_player_status_ui():
    raise RuntimeError('Could not save player status UI')
u.log('PLAYER_STATUS_UI_SAVED')
