"""Apply only approved status art. VFX and frozen icon still await user selection."""
import unreal as u

panel = u.load_asset('/Game/UI/HUD/WBP_EnemyTargetPanel')
poison = u.load_asset('/Game/Asset/fantasy_gui_4/sources/png/icons/flat/fg4_iconsFlat_drop_result')
assert panel and isinstance(poison, u.Texture2D)
widgets = {widget.get_name(): widget for widget in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(panel)}
assert all(name in widgets for name in ['Buffs', 'W_Buff', 'W_Buff_0', 'W_Buff_1'])
u.get_default_object(panel.generated_class()).set_editor_property('poisoned_icon', poison)
assert u.EditorAssetLibrary.save_loaded_asset(panel, False)
u.log('ELEMENTAL_STATUS_POISON_ICON_SAVED')
