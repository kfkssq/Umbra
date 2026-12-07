"""Explicit final visual calibration; use only when applying this revision."""
import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert 'ForgeWorkbenchSharedFrameScale' not in w,'This older calibration is superseded by match_forge_shared_styles.py; keep the current shared styles.'
for x in w.values():
    if isinstance(x,u.Image) and x.get_editor_property('brush').get_editor_property('draw_as')==u.SlateBrushDrawType.BORDER:
        b=x.get_editor_property('brush');b.set_editor_property('margin',u.Margin(.025,.025,.025,.025));x.set_brush(b)
    if isinstance(x,u.TextBlock):
        x.set_shadow_offset(u.Vector2D(1,1));x.set_shadow_color_and_opacity(u.LinearColor(0,0,0,.8))
name='旅者';audit={}
for path in u.EditorAssetLibrary.list_assets('/Game/UI/CharacterMenu',recursive=True):
    if path.split('.')[-1]!='WBP_HeroName':continue
    source=u.load_asset(path)
    for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(source):
        if isinstance(x,u.TextBlock):
            value=str(x.get_text());audit[x.get_name()]=value
            if value.strip() and value not in ['姓名','名称','Name','HeroName','Text Block']:name=value
default=u.get_default_object(bp.generated_class());default.set_editor_property('character_name_override',name)
w['ForgeCharacterName'].set_text(name)
w['ForgeCharacterName'].set_clipping(u.WidgetClipping.CLIP_TO_BOUNDS)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
eq=u.load_asset('/Game/UI/Forge/WBP_ForgeEquipment')
e={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(eq)}
e['HorizontalBox_70'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
e['HorizontalBox_70'].slot.set_padding(u.Margin(0,0,0,0))
for n in ['leftSide','rightSide']:
    e[n].set_height_override(578*1300/426)
    e[n].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    e[n].slot.set_padding(u.Margin(0,0,0,0))
for n in ['VerticalBox_71','VerticalBox']:
    e[n].slot.set_padding(u.Margin(0,0,0,0))
    e[n].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    for child in e[n].get_all_children():child.slot.set_padding(u.Margin(0,0,0,0))
# The outer forge frame already surrounds this area; omit the source's opaque portrait backing.
e['Image_40'].set_visibility(u.SlateVisibility.COLLAPSED)
u.BlueprintEditorLibrary.compile_blueprint(eq);assert u.EditorAssetLibrary.save_loaded_asset(eq,False)
Path(u.Paths.project_saved_dir(),'ForgePolish','refine.json').write_text(json.dumps({'name_source':audit,'display_name':name,'result':'passed'},ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':u.SystemLibrary.quit_editor()
