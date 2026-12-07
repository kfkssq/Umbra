"""Only update the two player HUD material references; preserve template sources."""
import unreal as u
for name,color in [('WBP_PlayerHealthBar','Green'),('WBP_PlayerResourceBar','Blue')]:
    bp=u.load_asset('/Game/UI/HUD/'+name)
    bar=next(w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp) if w.get_name()=='W_ProgressBar_Red')
    bar.set_editor_property('ProgressBarMaterial',u.load_asset('/Game/Asset/fantasy_gui_4/materials/progressbar/Mat_GUI_ProgressBar_'+color))
    assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
u.log('PLAYER_BAR_COLORS_GREEN_BLUE_SAVED')
