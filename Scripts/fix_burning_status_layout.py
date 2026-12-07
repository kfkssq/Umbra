"""Center the enemy card and reserve space for its status row; save only UI assets."""
import unreal as u

panel = u.load_asset('/Game/UI/HUD/WBP_EnemyTargetPanel')
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(panel)}
# ScaleToFitX preserves header scale but implicitly clips at the allotted height.
# Reserve status-row space in the HUD instead of painting outside a 100-high slot.
widgets['NameplateViewport'].set_stretch(u.Stretch.SCALE_TO_FIT_X)
widgets['MainSizeBox'].slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_LEFT)
widgets['MainSizeBox'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_TOP)
label = widgets.get('BurningLabel')
if label:
    label.remove_from_parent()
u.BlueprintEditorLibrary.compile_blueprint(panel)
if not u.EditorAssetLibrary.save_loaded_asset(panel, False):
    raise RuntimeError('Could not save target panel layout')
hud = u.load_asset('/Game/UI/HUD/WBP_CombatHUD')
hud_widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(hud)}
slot = hud_widgets['EnemyTargetPanel'].slot
assert isinstance(slot, u.CanvasPanelSlot)
slot.set_anchors(u.Anchors(u.Vector2D(0.5, 0.0), u.Vector2D(0.5, 0.0)))
slot.set_alignment(u.Vector2D(0.5, 0.0))
slot.set_auto_size(False)
slot.set_position(u.Vector2D(0.0, 24.0))
slot.set_size(u.Vector2D(360.0, 220.0 if 'PhysicalResilienceBar' in widgets and 'DefenseSideBySide' not in widgets else 160.0))
u.BlueprintEditorLibrary.compile_blueprint(hud)
if not u.EditorAssetLibrary.save_loaded_asset(hud, False):
    raise RuntimeError('Could not save centered target panel slot')
u.log('BURNING_STATUS_LAYOUT_SAVED')
