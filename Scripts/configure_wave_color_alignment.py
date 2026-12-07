"""Project-only presentation: horizontal centered ribbon and local color/opacity treatment."""
import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SlashWaveVFX'
fx=u.load_asset('/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly')
shutil.copy2(Path(u.Paths.project_content_dir())/'Skills/Greystone/FX/NS_SlashWave_ArcOnly.uasset',out/('NS_SlashWave-before-align-color-'+str(int(time.time()))+'.uasset'))
arcpath='/Game/Skills/Greystone/FX/MI_SlashWave_Arc'
arc=u.load_asset(arcpath) if u.EditorAssetLibrary.does_asset_exist(arcpath) else u.EditorAssetLibrary.duplicate_asset('/Game/Asset/Barbar/Materials/Sparks/MI_Flare_Spike',arcpath)
u.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(arc,'Depthfade',15.)
u.EditorAssetLibrary.save_loaded_asset(arc,False)
mp='/Game/Skills/Greystone/FX/M_SlashWave_Trail'
mat=u.load_asset(mp) if u.EditorAssetLibrary.does_asset_exist(mp) else None
if not mat:
 mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_SlashWave_Trail','/Game/Skills/Greystone/FX',u.Material,u.MaterialFactoryNew())
 mat.set_editor_properties(dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT))
 lib=u.MaterialEditingLibrary
 def node(cls,x,y):return lib.create_material_expression(mat,cls,x,y)
 color=node(u.MaterialExpressionParticleColor,-600,-100)
 gain=node(u.MaterialExpressionScalarParameter,-600,-280);gain.set_editor_properties(dict(parameter_name='TrailColorGain',default_value=.2))
 mul=node(u.MaterialExpressionMultiply,-300,-150)
 lib.connect_material_expressions(color,'RGB',mul,'A');lib.connect_material_expressions(gain,'',mul,'B')
 lib.connect_material_property(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 uv=node(u.MaterialExpressionTextureCoordinate,-650,230)
 mask=node(u.MaterialExpressionCustom,-450,230);mask.set_editor_property('code','return saturate((1.0-abs(UV.y*2.0-1.0))*8.0);');mask.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
 inp=u.CustomInput();inp.set_editor_property('input_name','UV');mask.set_editor_property('inputs',[inp]);lib.connect_material_expressions(uv,'',mask,'UV')
 opacity=node(u.MaterialExpressionScalarParameter,-450,420);opacity.set_editor_properties(dict(parameter_name='TrailOpacity',default_value=.65))
 alpha=node(u.MaterialExpressionMultiply,-220,220);lib.connect_material_expressions(color,'A',alpha,'A');lib.connect_material_expressions(mask,'',alpha,'B')
 final=node(u.MaterialExpressionMultiply,0,220);lib.connect_material_expressions(alpha,'',final,'A');lib.connect_material_expressions(opacity,'',final,'B');lib.connect_material_property(final,'',u.MaterialProperty.MP_OPACITY)
 lib.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat,False)
mat.set_editor_property('used_with_niagara_ribbons',True)
u.MaterialEditingLibrary.recompile_material(mat)
assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
tip='/Game/Skills/Greystone/FX/MI_SlashWave_Trail'
trail=u.load_asset(tip) if u.EditorAssetLibrary.does_asset_exist(tip) else u.AssetToolsHelpers.get_asset_tools().create_asset('MI_SlashWave_Trail','/Game/Skills/Greystone/FX',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
u.MaterialEditingLibrary.set_material_instance_parent(trail,mat)
u.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(trail,'TrailColorGain',1.)
u.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(trail,'TrailOpacity',.45)
assert u.EditorAssetLibrary.save_loaded_asset(trail,False)
assert u.UmbraSkillEditorLibrary.configure_wave_ribbon(fx,trail,arc)
assert u.EditorAssetLibrary.save_loaded_asset(fx,False)
(out/'presentation-aligned.txt').write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(fx,[]),encoding='utf8')
(out/'color-alignment.json').write_text(json.dumps(dict(arc_material=arc.get_path_name(),arc_depth_fade_cm=15,trail_material=trail.get_path_name(),trail_gain=1.,trail_opacity=.45,local_normal=[0,1,0],spawn_offset=[0,0,0],noise_strength=0),indent=2),encoding='utf8')
