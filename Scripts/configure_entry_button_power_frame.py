"""Adjust only the existing Entry button and legendary preview card, then inspect in PIE."""
import unreal as u
from pathlib import Path

def widgets(bp):
    return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}

entry=u.load_asset('/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry')
e=widgets(entry)
e['AllocateSize'].set_width_override(76)
e['AllocateSize'].set_height_override(76)
e['AllocateSize'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
e['AllocateSize'].slot.set_padding(u.Margin(12,0,16,0))
e['AllocateIconSize'].set_width_override(52)
e['AllocateIconSize'].set_height_override(52)
e['AllocateIconSize'].slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
e['AllocateIconSize'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
e['AllocateIconSize'].slot.set_padding(u.Margin(0,0,0,0))
style=e['AllocateButton'].widget_style
style.normal_padding=u.Margin(0,0,0,0)
style.pressed_padding=u.Margin(0,0,0,0)
e['AllocateButton'].set_style(style)
assert u.UmbraSkillEditorLibrary.save_authored_widget(entry)

primary=u.load_asset('/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute')
p=widgets(primary)
if 'LegendaryPowerEntry' in p:
    primary=u.load_asset('/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry')
    card=widgets(primary)['PowerFrame']
else:
    card=p['LegendaryPreviewCard']
brush=card.get_editor_property('background')
brush.tint_color=u.SlateColor(specified_color=u.LinearColor(.065,.036,.018,1))
outline=brush.outline_settings
outline.color=u.SlateColor(specified_color=u.LinearColor(.32,.21,.105,1))
outline.width=1.5
brush.outline_settings=outline
card.set_brush(brush)
card.set_brush_color(u.LinearColor(1,1,1,1))
assert u.UmbraSkillEditorLibrary.save_authored_widget(primary)

# Reuse the prior menu smoke without running its broader five-item migration.
root=Path(u.Paths.project_dir()).resolve()
smoke=(root/'Scripts/revise_character_menu_layout.py').read_text(encoding='utf8')
smoke=smoke.replace('    assert L.polish_character_menu()','    pass # Targeted two-asset authoring already completed')
smoke=smoke.replace("/'CharacterMenuPolishV2'","/'CharacterMenuPolishV3'")
exec(compile(smoke,str(root/'Scripts/revise_character_menu_layout.py'),'exec'),globals())
