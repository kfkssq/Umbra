"""Apply approved heavy shop layout using UE-only asset import and save."""
import unreal as u,json,shutil,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/ShopHeavyFinal';out.mkdir(exist_ok=True)
for name in ['WBP_Shop','WBP_TradeItemSlot','WBP_TradePlayerInventory','WBP_TradeMerchantInventory']:
    backup=out/(name+'_before.uasset')
    if not backup.exists():shutil.copy2(root/('Content/UI/Shop/'+name+'.uasset'),backup)
sources=[]
for name,ext,url in [('Greystone','png','https://media.fab.com/image_previews/gallery_images/0dddac88-0549-4b41-b887-391c5d473328/4110282a-795b-493f-8356-cfe1129a05e7.png'),('Gideon','jpg','https://cdn2.unrealengine.com/orion/heroAssets/Gideon/Hero_Header_Gideon-1920x1024-1416894594.jpg')]:
    src=root/f'SourceAssets/UI/ParagonArtwork/{name}.{ext}';path='/Game/Asset/ParagonArtwork/T_'+name
    if not u.EditorAssetLibrary.does_asset_exist(path):
        task=u.AssetImportTask();task.filename=str(src);task.destination_path='/Game/Asset/ParagonArtwork';task.destination_name='T_'+name;task.automated=True;task.save=True
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex=u.load_asset(path);assert tex
    tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
    sources.append(dict(character=name,author='Epic Games',url=url,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),asset=path,usage='Original promotional render, head/shoulder UV region in shop UMG; source unchanged',license='Epic Paragon promotional image; no separate image license stated by source. Do not infer a standalone image license from the model pack.'))
assert u.UmbraSkillEditorLibrary.refine_shop_heavy_frame()
import runpy
runpy.run_path(str(root/'Scripts/refine_shop_portrait_frames.py'))['apply']()
(root/'Docs/ShopPortraitSources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf8')
(out/'layout.json').write_text(json.dumps({'result':'passed','tree':u.UmbraSkillEditorLibrary.describe_widget(u.load_asset('/Game/UI/Shop/WBP_Shop'))},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()

