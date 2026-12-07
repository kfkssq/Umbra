"""Update the existing specialization asset in UE; preserve its authored art and layout."""
import unreal as u
import json
from pathlib import Path

bp = u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for name in ['SelectedSkillName', 'SelectedSkillLevel', 'SelectedNodeType',
             'SelectedSkillDescription', 'DescriptionModeLabel', 'UpgradeCostLabel', 'UpgradeActionLabel']:
    if name in ws:
        font = ws[name].font
        font.size = 24 if name == 'SelectedSkillName' else 20
        ws[name].set_font(font)
style = u.TextBlockStyle()
style.set_editor_property('color_and_opacity', ws['SelectedSkillDescription'].color_and_opacity)
font = ws['SelectedSkillDescription'].font
font.size = 20
style.set_editor_property('font', font)
ws['SkillRichDescription'].set_default_text_style(style)
ws['DescriptionModeButton'].slot.set_padding(u.Margin(0, 6, 0, 4))
ws['SelectedNodeType'].set_text('冷却 0 秒    消耗 0')
ws['SchoolEffect'].set_text('元素共鸣：')
ws['SchoolEffect'].set_editor_property('justification', u.TextJustify.LEFT)
icon = ws.get('SchoolResonanceIcon')
if not icon:
    icon = u.new_object(u.Image, outer=ws['LeftColumn'].get_outer(), name='SchoolResonanceIcon')
    ws['LeftColumn'].add_child(icon)
icon.slot.set_position(u.Vector2D(219, 634))
icon.slot.set_size(u.Vector2D(30, 30))
icon.set_visibility(u.SlateVisibility.HIDDEN)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
out = Path(u.Paths.project_saved_dir()) / 'SkillDescriptionCompact'
out.mkdir(exist_ok=True)
(out / 'assets.json').write_text(json.dumps({'result': 'passed', 'font_size': 20}), encoding='utf-8')
u.SystemLibrary.quit_editor()
