"""Reposition the existing character identity widgets through Unreal Editor."""
import unreal as u
bp=u.load_asset('/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo')
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
widgets['SizeBox_37'].set_height_override(760)
rects={'CharacterPortrait':(385,40,230,340),'CharacterPortraitFrame':(371,24,258,374),
    'CharacterNameText':(64,420,872,68),'CharacterClassText':(64,492,872,50),
    'CharacterLevelText':(64,550,872,48),'CharacterExperienceText':(64,610,872,44),
    'CharacterExperienceBar':(200,674,600,14),'IdentityDivider':(40,724,920,2)}
for name,(x,y,w,h) in rects.items():
    widget=widgets[name];widget.slot.set_position(u.Vector2D(x,y));widget.slot.set_size(u.Vector2D(w,h))
    if isinstance(widget,u.TextBlock):widget.set_editor_property('justification',u.TextJustify.CENTER)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('CENTERED_CHARACTER_IDENTITY_SAVED')

