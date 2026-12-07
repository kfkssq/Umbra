"""Author the shared armor/MR symbols through Unreal Editor, preserving other tooltip styles."""
import unreal as u
import json
from pathlib import Path

# Read the user's current Designer colors before authoring the destination.
styles = {}
for stat in ('Armor', 'MagicResistance'):
    source = u.load_asset('/Game/UI/HUD/StatsPanel/WBP_' + stat)
    images = [w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(source) if isinstance(w, u.Image)]
    assert len(images) == 1, stat
    image = images[0]
    styles[stat] = (image.get_editor_property('brush').get_editor_property('tint_color'),
                    image.get_editor_property('color_and_opacity'), image.get_render_opacity())

assert u.UmbraSkillEditorLibrary.configure_armor_tooltip_icons()
bp = u.load_asset('/Game/UI/Tooltip/WBP_TooltipKeyValueEntry')
widgets = u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)
report = {}
for name, texture, stat in [('ArmorValueIcon', 'breastplate', 'Armor'), ('MagicResistanceValueIcon', 'magic-shield', 'MagicResistance')]:
    icon = next(w for w in widgets if w.get_name() == name)
    assert isinstance(icon, u.Image)
    assert icon.get_editor_property('brush').get_editor_property('resource_object').get_name() == texture
    tint, color, opacity = styles[stat]
    brush = icon.get_editor_property('brush')
    brush.set_editor_property('tint_color', tint)
    icon.set_editor_property('brush', brush)
    icon.set_color_and_opacity(color)
    icon.set_render_opacity(opacity)
    assert icon.get_editor_property('brush').get_editor_property('tint_color').export_text() == tint.export_text()
    assert icon.get_editor_property('color_and_opacity').export_text() == color.export_text()
    assert icon.get_render_opacity() == opacity
    report[stat] = dict(tint=str(tint), color=str(color), opacity=opacity)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
out = Path(u.Paths.project_saved_dir()) / 'ArmorTooltipIcons'
out.mkdir(exist_ok=True)
(out / 'colors.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('ARMOR_TOOLTIP_ICONS_CONFIGURED')

