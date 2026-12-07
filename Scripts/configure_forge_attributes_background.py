"""Give the forge details drawer a filled Classic RPG UI background."""
import unreal as u

bp = u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
frame = widgets['SecondaryAttributesFrame']
frame.set_brush(widgets['MasterworkComparisonFrame'].brush)
frame.set_color_and_opacity(u.LinearColor(1, 1, 1, 1))
frame.set_render_opacity(1)
frame.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
assert frame.brush.draw_as == u.SlateBrushDrawType.BOX
assert 'info_window_2' in frame.brush.resource_object.get_path_name()
background = widgets.get('SecondaryAttributesBackground')
if not background:
    background = u.new_object(u.Image, outer=frame.get_outer(), name='SecondaryAttributesBackground')
    slot = widgets['SecondaryAttributesDrawer'].add_child_to_canvas(background)
    slot.set_anchors(u.Anchors(u.Vector2D(0, 0), u.Vector2D(1, 1)))
    slot.set_offsets(u.Margin(8, 8, 8, 8))
    slot.set_z_order(-1)
brush = u.SlateBrush()
brush.set_editor_property('draw_as', u.SlateBrushDrawType.IMAGE)
brush.set_editor_property('tint_color', u.SlateColor(specified_color=u.LinearColor(.018, .014, .012, 1)))
background.set_brush(brush)
background.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
# Existing authoring entry releases package loaders and saves through Unreal;
# its already-migrated layout branch preserves the current Designer geometry.
assert u.UmbraSkillEditorLibrary.configure_forge_affix_comparison()
