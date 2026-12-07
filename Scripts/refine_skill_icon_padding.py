"""Presentation-only refinement: hide view tools, plain levels, inset skill artwork."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillSpecialization';out.mkdir(exist_ok=True)
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
tree=ws['LeftColumn'].get_outer()
# Keep required native bindings serialized, but remove the controls from presentation and hit testing.
for name in ['SkillViewTools','ZoomLabel','ZoomLabelFrame','ZoomLabelFrameFill','ResetViewButton','HeaderLevelFrame','SelectedSkillLevelFrame']:
    if name in ws:ws[name].set_visibility(u.SlateVisibility.COLLAPSED)
for name in ['HeaderLevel','SelectedSkillLevel']:
    ws[name].set_text('技能等级 —');ws[name].set_tool_tip_text('技能等级（占位）')
    ws[name].set_auto_wrap_text(False)

count=0
for n in list(ws.values()):
    if not isinstance(n,u.UmbraSkillTreeNode) or n.node_kind!=0:continue
    content=n.get_content()
    if isinstance(content,u.ScaleBox):fit=content
    else:
        n.clear_children()
        fit=u.new_object(u.ScaleBox,outer=tree,name=n.get_name()+'IconFit')
        n.add_child(fit);fit.add_child(content)
    fit.set_stretch(u.Stretch.SCALE_TO_FIT)
    fit.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
    inset=16 if n.shortcut else 17
    fit.slot.set_padding(u.Margin(inset,inset,inset,inset))
    fit.slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_FILL)
    fit.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    # Button-slot padding owns the inset, with no pressed-state displacement.
    style=n.widget_style;style.normal_padding=u.Margin(0,0,0,0);style.pressed_padding=u.Margin(0,0,0,0);n.set_style(style)
    count+=1
assert count==12
right=ws['RightColumn'];icon=ws['SelectedSkillIcon']
frame=ws.get('SelectedSkillIconFrame')
if frame is None:
    frame=u.new_object(u.Image,outer=tree,name='SelectedSkillIconFrame');right.add_child(frame)
frame.set_brush_from_texture(u.load_asset('/Game/Asset/fantasy_gui_4/textures/buttons/fg4_slotBrown'))
frame.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
frame.slot.set_position(u.Vector2D(24,28));frame.slot.set_size(u.Vector2D(72,72))
icon.remove_from_parent();right.add_child(icon)
icon.slot.set_position(u.Vector2D(35,39));icon.slot.set_size(u.Vector2D(50,50))
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
(out/'padding.json').write_text(json.dumps({'result':'passed','inset_shortcut':16,'inset_core':17,'icons':count,'plain_levels':True,'view_tools_hidden':True},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
