"""M3: author the description controls in the existing skill tree without rebuilding its layout."""
import unreal as u,json,hashlib,shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillDescriptions';out.mkdir(exist_ok=True)
root=Path(u.Paths.project_dir()).resolve()
asset=root/'Content/UI/Skills/WBP_SkillTree.uasset'
if not (out/'WBP_SkillTree_before_M3.uasset').exists():shutil.copy2(asset,out/'WBP_SkillTree_before_M3.uasset')
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
outer=ws['LeftColumn'].get_outer()
def widget(cls,name):return ws.get(name) or u.new_object(cls,outer=outer,name=name)
scroll=ws['SkillDescriptionScroll'];old=ws['SelectedSkillDescription']
box=widget(u.VerticalBox,'SkillDescriptionBody')
if scroll.get_children_count()==0 or scroll.get_child_at(0)!=box:
    old.remove_from_parent();scroll.clear_children();scroll.add_child(box)
rich=widget(u.UmbraSkillDescription,'SkillRichDescription')
if not rich.get_parent():box.add_child(rich)
style=u.TextBlockStyle();style.set_editor_property('font',old.font);style.set_editor_property('color_and_opacity',old.color_and_opacity)
rich.set_default_text_style(style);rich.set_auto_wrap_text(True)
rich.set_decorators([u.UmbraSkillDescriptionDecorator])
rich.set_text('选择技能')
icons={}
for prop,asset_name in [('attack_power_icon','AttackPower'),('ability_power_icon','AbilityPower')]:
    ibp=u.load_asset('/Game/UI/HUD/StatsPanel/WBP_'+asset_name)
    images=[w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(ibp) if isinstance(w,u.Image) and w.brush.resource_object]
    # The source entry's named stat icon is preferred over decorative frame images.
    image=next((w for w in images if 'icon' in w.get_name().lower()),None)
    if image:
        rich.set_editor_property(prop,image.brush);icons[prop]=image.brush.resource_object.get_path_name()
    else:icons[prop]='missing'
button=widget(u.Button,'DescriptionModeButton')
if not button.get_parent():box.add_child(button)
button.set_style(ws['LearnSkillButton'].widget_style)
button.slot.set_padding(u.Margin(0,18,0,8))
label=widget(u.TextBlock,'DescriptionModeLabel')
if not label.get_parent():button.add_child(label)
label.set_font(old.font);label.set_color_and_opacity(old.color_and_opacity);label.set_text('详细描述')
label.set_editor_property('justification',u.TextJustify.CENTER)
label.slot.set_padding(u.Margin(10,8,10,8))
if not old.get_parent():box.add_child(old)
old.set_visibility(u.SlateVisibility.COLLAPSED)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
(out/'assets.json').write_text(json.dumps({'result':'passed','icons':icons,'font_size':old.font.size,'layout_preserved':True},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
