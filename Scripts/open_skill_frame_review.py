"""Run from the editor Python console during PIE. Adds only a transient review overlay."""
import unreal as u
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
assert world,'Start PIE first; this script does not change the current map or gameplay settings.'
pc=u.GameplayStatics.get_player_controller(world,0)
assert pc
for widget in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,False):
    if widget.get_class().get_path_name().startswith('/Game/UI/Review/SkillFrame/WBP_SkillFrameReview.'):
        widget.remove_from_parent()
skill_frame_review=u.UmbraSkillFrameReviewLibrary.show_review(pc)
assert skill_frame_review
u.UmbraSkillFrameReviewLibrary.set_board_time(skill_frame_review,0.,True)
