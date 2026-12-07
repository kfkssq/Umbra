"""Author isolated FireBurn review material/system using the approved existing atlas."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'FireBurnBody';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
path='/Game/Combat/Elements/M_FireBurn_BodyPreview'
mat=u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_FireBurn_BodyPreview','/Game/Combat/Elements',u.Material,u.MaterialFactoryNew())
assert mat
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('enable_responsive_aa',True)
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_NIAGARA_SPRITES)
M.delete_all_material_expressions(mat)
tex=M.create_material_expression(mat,u.MaterialExpressionTextureObjectParameter,-650,0)
tex.set_editor_property('parameter_name','FireAtlas')
tex.set_editor_property('texture',u.load_asset('/Game/Asset/ProjectileHitVFX/_GenericSource/Texture/T_Vfx_Stamp_FireBurn_84'))
uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-650,120)
age=M.create_material_expression(mat,u.MaterialExpressionParticleRelativeTime,-650,240)
custom=M.create_material_expression(mat,u.MaterialExpressionCustom,-300,0)
custom.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT4)
inputs=[]
for name in ['Atlas','UV','Age']:
 entry=u.CustomInput();entry.set_editor_property('input_name',name);inputs.append(entry)
custom.set_editor_property('inputs',inputs)
# Each particle plays the selected 32-frame atlas once during its short life.
# Births are staggered by the emitter; no global synchronized flipbook clock.
custom.set_editor_property('code','''
float frame=min(floor(saturate(Age)*32.0),31.0);
float2 cell=float2(fmod(frame,8.0),floor(frame/8.0));
float2 atlasUV=(cell+clamp(UV,0.004,0.996))/float2(8.0,4.0);
float3 fire=Texture2DSample(Atlas,AtlasSampler,atlasUV).rgb;
float fade=smoothstep(0.0,0.12,Age)*(1.0-smoothstep(0.65,1.0,Age));
float coverage=saturate(max(fire.r,max(fire.g,fire.b))*1.4);
return float4(fire*1.1,fade*coverage);
''')
for node,name in [(tex,'Atlas'),(uv,'UV'),(age,'Age')]:assert M.connect_material_expressions(node,'',custom,name)
for opacity,prop in [(False,u.MaterialProperty.MP_EMISSIVE_COLOR),(True,u.MaterialProperty.MP_OPACITY)]:
 mask=M.create_material_expression(mat,u.MaterialExpressionComponentMask,0,160 if opacity else 0)
 for n in ['r','g','b','a']:mask.set_editor_property(n,(n=='a')==opacity)
 assert M.connect_material_expressions(custom,'',mask,'')
 assert M.connect_material_property(mask,'',prop)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
report=u.UmbraBurningPreviewLibrary.build_fire_burn(mat)
(out/'system-audit.txt').write_text(report,encoding='utf-8')
system=u.load_asset('/Game/Combat/Elements/NS_FireBurn_BodyPreview');assert system
assert E.save_loaded_asset(system,False)
u.log('FIREBURN_BODY_PREVIEW_CONFIGURED')
