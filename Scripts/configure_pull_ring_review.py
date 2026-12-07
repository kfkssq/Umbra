"""Review-only derivative of project targeting decal; no gameplay binding."""
import unreal as u
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
path='/Game/Skills/Greystone/Review/Pull/M_PullRingReview'
mat=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/TargetingPrototype/M_TargetCircle',path)
assert mat
M.delete_all_material_expressions(mat)
mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=u.BlendMode.BLEND_TRANSLUCENT))
uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-500,0)
custom=M.create_material_expression(mat,u.MaterialExpressionCustom,0,0)
inputs=[]
for name in ['UV','Strength']:
    item=u.CustomInput();item.set_editor_property('input_name',name);inputs.append(item)
custom.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,code='float2 p=(UV-.5)*2; float r=length(p); float aa=max(fwidth(r),.003); float ring=(1-smoothstep(.94-aa,.94+aa,r))*smoothstep(.87-aa,.87+aa,r); float gap=smoothstep(.08,.13,abs(sin(atan2(p.y,p.x)*2))); return ring*gap*Strength*.6;'))
M.connect_material_expressions(uv,'',custom,'UV')
strength=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-500,180)
strength.set_editor_properties(dict(parameter_name='Strength',default_value=1.))
M.connect_material_expressions(strength,'',custom,'Strength')
color=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,0,300)
color.set_editor_properties(dict(parameter_name='Tint',default_value=u.LinearColor(.08,.32,.48,1)))
M.connect_material_property(custom,'',u.MaterialProperty.MP_OPACITY)
M.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
u.log('PULL_RING_REVIEW_READY')
