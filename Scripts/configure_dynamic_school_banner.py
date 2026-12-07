"""Author textures, UI material, centralized styles and editable WBP through UE 5.8."""
import unreal as u
from pathlib import Path
import json, shutil, datetime
root=Path(u.Paths.project_dir()).resolve(); out=root/'Saved/SchoolBannerDynamic';out.mkdir(parents=True,exist_ok=True)
assets=u.AssetToolsHelpers.get_asset_tools(); E=u.EditorAssetLibrary; M=u.MaterialEditingLibrary
texture_dir='/Game/Asset/SchoolBannerMaster'
textures=[]
for name,mask in [('T_Banner_Base',False),('T_Banner_ClothMask',True)]:
    path=texture_dir+'/'+name
    task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(root/'SourceAssets/SchoolBannerMaster'/f'{name}.png'),destination_path=texture_dir,destination_name=name,automated=True,replace_existing=True,save=False))
    assets.import_asset_tasks([task]); t=u.load_asset(path);assert t
    t.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_MASKS if mask else u.TextureCompressionSettings.TC_EDITOR_ICON,
        srgb=not mask,lod_group=u.TextureGroup.TEXTUREGROUP_UI,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        never_stream=True,filter=u.TextureFilter.TF_BILINEAR,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP))
    # Grayscale mask stays uncompressed to prevent block artifacts along narrow gold trim.
    if mask:t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_GRAYSCALE)
    assert E.save_loaded_asset(t,False);textures.append(t)
matpath='/Game/UI/Skills/M_SchoolBanner'
mat=u.load_asset(matpath) if E.does_asset_exist(matpath) else assets.create_asset('M_SchoolBanner','/Game/UI/Skills',u.Material,u.MaterialFactoryNew())
mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_UI,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True))
M.delete_all_material_expressions(mat)
def node(cls,x,y,**props):
    n=M.create_material_expression(mat,cls,x,y)
    for k,v in props.items():n.set_editor_property(k,v)
    return n
base=node(u.MaterialExpressionTextureSampleParameter2D,-800,-250,parameter_name='BannerTexture',texture=textures[0],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
mask=node(u.MaterialExpressionTextureSampleParameter2D,-800,100,parameter_name='ClothMask',texture=textures[1],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
tint=node(u.MaterialExpressionVectorParameter,-800,400,parameter_name='ClothTint',default_value=u.LinearColor(1,1,1,1))
strength=node(u.MaterialExpressionScalarParameter,-550,450,parameter_name='TintStrength',default_value=0.)
bright=node(u.MaterialExpressionScalarParameter,-550,550,parameter_name='ClothBrightness',default_value=1.)
contrast=node(u.MaterialExpressionScalarParameter,-550,650,parameter_name='ClothContrast',default_value=1.)
custom=node(u.MaterialExpressionCustom,0,0,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
    code='float L = dot(Base, float3(0.2126,0.7152,0.0722));\nfloat Shade = pow(max(L / 0.25, 0.0001), max(Contrast,0.1)) * max(Brightness,0);\nreturn lerp(Base, saturate(Tint * Shade), saturate(Mask) * saturate(Strength));')
inputs=[]
for name in ['Base','Mask','Tint','Strength','Brightness','Contrast']:
    inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
custom.set_editor_property('inputs',inputs)
for src,pin,dst in [(base,'RGB','Base'),(mask,'R','Mask'),(tint,'RGB','Tint'),(strength,'','Strength'),(bright,'','Brightness'),(contrast,'','Contrast')]:
    assert M.connect_material_expressions(src,pin,custom,dst)
assert M.connect_material_property(custom,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
assert M.connect_material_property(base,'A',u.MaterialProperty.MP_OPACITY)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)

path='/Game/UI/Skills/DA_SchoolBannerStyles'
factory=u.DataAssetFactory();factory.set_editor_property('data_asset_class',u.UmbraSchoolBannerStyles)
styles=u.load_asset(path) if E.does_asset_exist(path) else assets.create_asset('DA_SchoolBannerStyles','/Game/UI/Skills',u.UmbraSchoolBannerStyles,factory)
styles.set_editor_property('banner_material',mat)
rows=[('FIRE','783329','DDB477','fire'),('COLD','315675','C1DCE8','snow'),('LIGHTNING','514077','CDB7F0','energy'),
      ('RADIANT','C3B28B','D9BA78','star'),('POISON','777C37','C5CF81','drop'),('SHADOW','33303F','B6A1CC','skull')]
def linear(h):
    values=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return u.LinearColor(*[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values],1)
mapping={};report=[]
for element,cloth,emblem,icon in rows:
    iconpath='/Game/Asset/fantasy_gui_4/sources/png/icons/'+('items/fg4_icons_emblemSkull_result' if icon=='skull' else 'flat/fg4_iconsFlat_'+icon+'_result')
    texture=u.load_asset(iconpath);assert isinstance(texture,u.Texture2D),iconpath
    style=u.UmbraBannerStyle();style.set_editor_properties(dict(cloth_tint=linear(cloth),tint_strength=1.,cloth_brightness=1.,cloth_contrast=1.,
        emblem=texture,emblem_color=linear(emblem),emblem_size=u.Vector2D(190,190),emblem_offset=u.Vector2D(0,-25),emblem_opacity=.86))
    mapping[getattr(u.UmbraWeaponDamageType,element)]=style
    report.append(dict(element=element,cloth=cloth,emblem_color=emblem,icon=iconpath))
styles.set_editor_property('schools',mapping);assert E.save_loaded_asset(styles,False)
shutil.copy2(root/'Content/UI/Skills/WBP_SkillTree.uasset',out/('before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
assert u.UmbraSkillEditorLibrary.configure_school_banner()
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert 'SchoolBanner' in ws and 'SchoolBannerSwitcher' not in ws
assert len([w for w in ws.values() if isinstance(w,u.UmbraSkillTreeNode)])==42
assert u.UmbraSkillEditorLibrary.render_service_screen(bp,str(out/'page_neutral.png'),u.Vector2D(1695,900))
(out/'assets.json').write_text(json.dumps({'result':'passed','schools':report,'material':matpath,'styles':path},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
