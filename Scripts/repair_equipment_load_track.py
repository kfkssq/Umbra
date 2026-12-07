"""Restore only the equipment load track; preserve authored fill art and layout."""
import unreal as u

bp = u.load_asset('/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment')
assert bp
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
bar = widgets['EquipLoadBar']
style = bar.get_editor_property('widget_style')
# Match AddEquipmentLoadUI's rounded background. NoDrawType makes zero load
# indistinguishable from a missing widget even though the data binding works.
style.set_editor_property('background_image', u.SlateBrush(
    draw_as=u.SlateBrushDrawType.ROUNDED_BOX,
    tint_color=u.SlateColor(specified_color=u.LinearColor(.12, .12, .12, .85))))
bar.set_editor_property('widget_style', style)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log('EQUIPMENT_LOAD_TRACK_REPAIRED')
