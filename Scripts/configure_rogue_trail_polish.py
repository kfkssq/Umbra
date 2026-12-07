"""Author independent path material and narrowly update arrow cosmetics via UE."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueTrailPolish';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
root='/Game/Skills/Rogue/ArrowComparison'
path=root+'/M_ArrowPath'
mat=u.load_asset(path)
if not mat:mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_ArrowPath',root,u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('used_with_spline_meshes',True)
uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-500,0)
fade=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-500,150);fade.set_editor_properties(dict(parameter_name='Fade',default_value=1.))
color=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,-500,300);color.set_editor_properties(dict(parameter_name='TrailColor',default_value=u.LinearColor(.3,.35,.4,1)))
mask=M.create_material_expression(mat,u.MaterialExpressionCustom,0,0)
inputs=[]
for name in ['UV','Fade']:
 item=u.CustomInput();item.set_editor_property('input_name',name);inputs.append(item)
mask.set_editor_property('inputs',inputs)
mask.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
mask.set_editor_property('code','float edge = saturate(1-abs(UV.y*2-1)); return pow(edge,1.5)*saturate(Fade)*0.8;')
M.connect_material_expressions(uv,'',mask,'UV');M.connect_material_expressions(fade,'',mask,'Fade')
M.connect_material_property(mask,'',u.MaterialProperty.MP_OPACITY)
M.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
mesh=u.load_asset('/Engine/BasicShapes/Plane')
colors={u.UmbraWeaponDamageType.COLD:u.LinearColor(.12,.65,1.5,1),u.UmbraWeaponDamageType.FIRE:u.LinearColor(1.5,.24,.025,1),u.UmbraWeaponDamageType.POISON:u.LinearColor(.16,1.1,.06,1)}
report={}
for name in ['RapidFire','PenetratingShot']:
 d=u.load_asset('/Game/Skills/Rogue/DA_'+name);assert d
 backup=root+'/Rollback/DA_'+name+'_BeforeTrailPolish'
 if not E.does_asset_exist(backup):
  assert E.duplicate_asset(d.get_path_name().split('.')[0],backup);assert E.save_asset(backup,False)
 quick=name=='RapidFire'
 before={'base':str(d.arrow_base_visual),'schools':str(d.arrow_school_visuals)}
 def trail(v,color,ice=False):
  v.set_editor_properties(dict(trail_material=mat,trail_mesh=mesh,trail_color=color,
   trail_length=220. if quick else (450. if ice else 350.),trail_seconds=.12 if quick else (.22 if ice else .18),trail_width=7. if quick else (18. if ice else 12.)))
  return v
 base=trail(d.arrow_base_visual,u.LinearColor(.06,.075,.09,1))
 base.set_editor_property('trail_width',9. if quick else 16.)
 # Neutral materials are configured separately by configure_rogue_neutral_arrow.py.
 # Hue shifts alone were tested and rejected (pink instead of neutral).
 d.set_editor_property('arrow_base_visual',base)
 rows=d.arrow_school_visuals
 for key in list(rows):
  v=trail(rows[key],colors.get(key,u.LinearColor(.32,.36,.4,1)),key==u.UmbraWeaponDamageType.COLD)
  if key==u.UmbraWeaponDamageType.POISON:
   fp=v.impact_float_parameters;fp['User.ColorHue']=.5;v.set_editor_property('impact_float_parameters',fp)
   if quick:
    fp=v.flight_float_parameters;fp['User._ColorHUe']=.25;v.set_editor_property('flight_float_parameters',fp)
  rows[key]=v
 d.set_editor_property('arrow_school_visuals',rows)
 assert E.save_loaded_asset(d,False)
 report[name]={'before':before,'after':{'base':str(base),'schools':str(rows)},'backup':backup}
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
