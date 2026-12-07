"""Author the XP strip using static UI pack textures; runtime supplies progression."""
import unreal as u
assert u.UmbraSkillEditorLibrary.create_experience_bar_placeholder()
assert u.UmbraSkillEditorLibrary.configure_static_progress_ui()
assert u.UmbraSkillEditorLibrary.configure_progression_hud()
