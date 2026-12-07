"""M2: editable layout and visual hierarchy; no progression, damage or school rule edits."""
import unreal as u,json,shutil,datetime,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SkillSpecialization';out.mkdir(parents=True,exist_ok=True)
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree');assert bp
shutil.copy2(root/'Content/UI/Skills/WBP_SkillTree.uasset',out/('before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
tree=ws['LeftColumn'].get_outer();screen=ws['ScreenCanvas'];left=ws['LeftColumn'];middle=ws['MiddleColumn'];right=ws['RightColumn']
definitions={n.definition for n in ws.values() if isinstance(n,u.UmbraSkillTreeNode)}
def hashes():return {d.get_path_name():hashlib.sha256((root/'Content'/(d.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')).read_bytes()).hexdigest() for d in definitions}
before=hashes()
basefont=ws['SelectedSkillDescription'].font
ivory=u.LinearColor(.83,.76,.60,1);muted=u.LinearColor(.48,.43,.33,1)
def obj(cls,name):
    if name not in ws:ws[name]=u.new_object(cls,outer=tree,name=name)
    return ws[name]
def place(w,parent,x,y,width,height):
    if w.get_parent()!=parent:w.remove_from_parent();parent.add_child(w)
    s=w.slot;s.set_anchors(u.Anchors(u.Vector2D(0,0),u.Vector2D(0,0)));s.set_alignment(u.Vector2D(0,0));s.set_position(u.Vector2D(x,y));s.set_size(u.Vector2D(width,height));return w
def label(name,text,parent,x,y,width,height,size=24,center=False,color=None):
    w=obj(u.TextBlock,name);place(w,parent,x,y,width,height)
    f=ws['SelectedSkillDescription'].font;f.size=size;w.set_font(f)
    w.set_text(text);w.set_color_and_opacity(u.SlateColor(specified_color=color or ivory));w.set_auto_wrap_text(True)
    w.set_editor_property('justification',u.TextJustify.CENTER if center else u.TextJustify.LEFT)
    w.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE);return w
def image(name,texture,parent,x,y,width,height):
    w=obj(u.Image,name);place(w,parent,x,y,width,height);w.set_brush_from_texture(texture)
    w.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE);return w
def badge(name,text,parent,x,y,width,height):
    frame=image(name+'Frame',None,parent,x,y,width,height);frame.set_brush(ws['AvailablePointsFrame'].brush)
    return label(name,text,parent,x+4,y+3,width-8,height-6,22,True)
def move(name,parent,x,y,width,height):
    if name in ws:place(ws[name],parent,x,y,width,height)
marker=obj(u.CanvasPanel,'SkillSpecializationLayout');place(marker,screen,0,0,1,1);marker.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
label('TreeHeading','技能专精',screen,32,27,268,56,36)
label('HeaderSkillName','斩切波',screen,530,30,390,48,30,True)
badge('HeaderLevel','— / —',screen,940,35,155,42).set_tool_tip_text('技能等级 / 最大等级（占位）')
move('AvailablePointsLabel',screen,1375,37,190,40)
for n in ['AvailablePointsFrameFill','AvailablePointsFrame']:move(n,screen,1570,32,90,46)
move('AvailablePoints',screen,1574,35,82,40)
sep=u.load_asset('/Game/Asset/fantasy_gui_4/textures/borders/fg4_separator1')
for name,x in [('HeaderOrnamentLeft',340),('HeaderOrnamentRight',1120)]:
    image(name,sep,screen,x,49,165,12).set_color_and_opacity(u.LinearColor(.40,.28,.13,1))

label('SchoolHeading','元素学派',left,24,24,252,40,24,True)
place(ws['SchoolBanner'],left,-75,62,450,470)
label('SchoolName','未附魔',left,24,540,252,42,28,True)
label('SchoolStatus','无元素学派',left,24,586,252,32,22,True,color=muted)
label('SchoolEffect','学派效果  —',left,24,632,252,36,24,True,color=muted)
label('SchoolSourceHeading','学派来源',left,24,686,252,32,24,False,color=muted)
label('SchoolSourceName','—',left,24,724,252,54,24)
tools=obj(u.CanvasPanel,'SkillViewTools');place(tools,middle,610,564,400,44)
for n in ['ZoomLabelFrameFill','ZoomLabelFrame']:move(n,tools,0,0,120,44)
move('ZoomLabel',tools,4,3,112,38);move('ResetViewButton',tools,134,0,266,44)
ws['ResetViewButton'].get_content().set_text('重置视图')

first=ws['SkillShortcut0'].definition
image('SelectedSkillIcon',first.icon,right,24,28,72,72)
label('SelectedSkillName',str(first.display_name),right,112,26,229,48,28)
badge('SelectedSkillLevel','— / —',right,112,78,155,38).set_tool_tip_text('技能等级 / 最大等级（占位）')
label('SelectedNodeType','现有技能',right,24,128,317,36,24,False,color=muted)
image('DetailSeparator',sep,right,24,177,317,8).set_color_and_opacity(u.LinearColor(.40,.28,.13,1))
move('SkillDescriptionScroll',right,24,202,317,450)
label('UpgradeCostLabel','升级消耗  —',right,24,662,317,34,22,False,color=muted)
ws['LearnSkillButton'].set_is_enabled(False)
ws['LearnSkillButton'].set_tool_tip_text('技能等级、消耗和成长数据尚未配置。')

square=u.load_asset('/Game/Asset/fantasy_gui_4/textures/buttons/fg4_slotBrown')
roundframe=u.load_asset('/Game/Asset/fantasy_gui_4/textures/buttons/fg4_slotBrownRound1')
lock=u.load_asset('/Game/Asset/fantasy_gui_4/sources/png/icons/flat/fg4_iconsFlat_lockClosed_result')
for n in list(ws.values()):
    if not isinstance(n,u.UmbraSkillTreeNode):continue
    kind=n.node_kind;short=n.shortcut
    style=n.widget_style;brush=style.normal;brush.set_editor_property('resource_object',roundframe if kind==1 else square)
    brush.set_editor_property('draw_as',u.SlateBrushDrawType.IMAGE)
    style.normal=brush;style.hovered=brush;style.pressed=brush;style.normal_padding=u.Margin(7,7,7,7);style.pressed_padding=u.Margin(7,7,7,7);n.set_style(style)
    n.set_background_color(u.LinearColor(.65,.57,.42,1))
    if short:continue
    s=n.slot;old=s.get_size();center=s.get_position()+old*.5
    size=[110,66,82,82,72,72][kind]
    s.set_size(u.Vector2D(size,size));s.set_position(center-u.Vector2D(size*.5,size*.5))
    angle=45 if kind in (2,3) else 0;n.set_render_transform_angle(angle)
    content=n.get_content()
    if kind>=4:
        if not isinstance(content,u.Image):
            n.clear_children();content=obj(u.Image,n.get_name()+'Lock');n.add_child(content)
        content.set_brush_from_texture(lock);content.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
        content.slot.set_padding(u.Margin(12,12,12,12))
    elif kind:
        content.set_render_transform_angle(-angle);content.set_text('+' if kind==1 else '·')
    n.set_tool_tip_text('现有技能' if kind==0 else '节点占位，尚未配置解锁或升级规则。')
    n.set_render_opacity(1 if kind==0 else .72)
for name,w in ws.items():
    if name.startswith('BranchEdge_'):w.set_color_and_opacity(u.LinearColor(.17,.105,.045,1))
assert before==hashes(),'Skill definitions changed'
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
for width,height in [(1695,900),(1280,720),(1920,1080)]:
    assert u.UmbraSkillEditorLibrary.render_service_screen(bp,str(out/f'page_{width}.png'),u.Vector2D(width,height))
(out/'assets.json').write_text(json.dumps({'result':'passed','definitions_unchanged':True,'definition_hashes':before,'placeholder_progression':True},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
