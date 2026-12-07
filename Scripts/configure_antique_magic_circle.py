"""Import the approved antique diagram and add a non-interactive background to the existing WBP."""
import unreal as u,json,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/AntiqueMagicCircle';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;path='/Game/Asset/AntiqueMagicCircle/T_AntiqueMagicCircle'
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(root/'SourceAssets/AntiqueMagicCircle/T_AntiqueMagicCircle.png'),destination_path='/Game/Asset/AntiqueMagicCircle',destination_name='T_AntiqueMagicCircle',automated=True,replace_existing=True,save=False))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);texture=u.load_asset(path);assert texture
texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,srgb=True,lod_group=u.TextureGroup.TEXTUREGROUP_UI,
    mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,filter=u.TextureFilter.TF_BILINEAR,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP))
assert E.save_loaded_asset(texture,False)
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree');assert bp
backup=out/'WBP_SkillTree_before_rune.uasset'
if not backup.exists():shutil.copy2(root/'Content/UI/Skills/WBP_SkillTree.uasset',backup)
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
board=ws['BranchPlaceholderCanvas'];rune=ws.get('AntiqueRuneCircle')
if not rune:
    rune=u.new_object(u.Image,outer=board.get_outer(),name='AntiqueRuneCircle');ws['MiddleColumn'].add_child(rune)
    rune.slot.set_anchors(u.Anchors(u.Vector2D(.5,.5),u.Vector2D(.5,.5)));rune.slot.set_alignment(u.Vector2D(.5,.5))
    rune.slot.set_position(u.Vector2D(0,-85));rune.slot.set_size(u.Vector2D(480*1280/1316,480));rune.slot.set_z_order(ws['ParchmentSkillPages'].slot.get_z_order()+1)
    ws['TreeViewport'].slot.set_z_order(rune.slot.get_z_order()+1)
    rune.set_color_and_opacity(u.LinearColor(.065,.035,.015,.38))
rune.set_brush_from_texture(texture)
rune.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
ws['TreeViewport'].set_clipping(u.WidgetClipping.CLIP_TO_BOUNDS)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
assert rune.slot.get_z_order()<ws['TreeViewport'].slot.get_z_order()
(out/'assets.json').write_text(json.dumps({'result':'passed','source_candidate':'M2 A2 14r.svg','asset':path,'widget':'AntiqueRuneCircle','parent':rune.get_parent().get_name(),'size':[rune.slot.get_size().x,rune.slot.get_size().y],'full_plate_preserved':True,'opacity':rune.color_and_opacity.a,'z_order':rune.slot.get_z_order()},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
