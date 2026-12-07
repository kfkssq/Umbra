"""Increase confirmation height without overwriting other shop Designer edits."""
import unreal as u
bp=u.load_asset('/Game/UI/Shop/WBP_Shop')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
w['ConfirmTradeButton'].slot.set_position(u.Vector2D(514,902))
w['ConfirmTradeButton'].slot.set_size(u.Vector2D(324,60))
s=w['ConfirmTradeButtonLabel'].slot
s.set_padding(u.Margin(8,6,8,6));s.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER);s.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
for n in ['PlayerOfferGrid','MerchantOfferGrid']:w[n].set_render_scale(u.Vector2D(.90,.90))
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.SystemLibrary.quit_editor()
