"""Review-only circle using the existing aim-indicator shading, plus visible inward arcs."""
import unreal as u
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
path='/Game/Skills/Greystone/Review/Pull/M_InwardBoundaryReview'
mat=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/TargetingPrototype/M_TargetCircle',path)
M.delete_all_material_expressions(mat)
mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=u.BlendMode.BLEND_TRANSLUCENT))
def link(*args):assert M.connect_material_expressions(*args),str(args)
def prop(*args):assert M.connect_material_property(*args),str(args)
scalar={'Age':0.,'Strength':1.,'WorldRadius':750.,'EdgeWidth':3.,'OutlineWidth':4.,'WindOpacity':.8,'WindWidth':12.}
vectors={'Tint':u.LinearColor(1,1,1,1),'OutlineColor':u.LinearColor(.006,.006,.006,1)}
params={'UV':M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-800,-100)}
for j,(name,value) in enumerate(scalar.items()):
 n=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-800,j*100);n.set_editor_properties(dict(parameter_name=name,default_value=value));params[name]=n
for j,(name,value) in enumerate(vectors.items()):
 n=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,-1100,j*100);n.set_editor_properties(dict(parameter_name=name,default_value=value));params[name]=n
inputs=[]
for name in params:
 x=u.CustomInput();x.set_editor_property('input_name',name);inputs.append(x)
code='''float2 p=(UV-.5)*2*WorldRadius; float r=length(p); float depth=WorldRadius-r;
float aa=max(fwidth(r),.65); float inside=saturate(depth/aa);
// Same fixed-width white edge / dark outline as M_TargetCircle Preview=1.
float white=1-smoothstep(EdgeWidth-aa,EdgeWidth+aa,depth);
float dark=1-smoothstep(EdgeWidth+OutlineWidth-aa,EdgeWidth+OutlineWidth+aa,depth);
float angle=atan2(p.y,p.x);
// Positive time in radial phase moves crests inward: 225 cm/s at radius750.
float phase=frac(r/WorldRadius*3+Age*.9+.06*sin(angle*3));
float stripeDistance=abs(phase-.5)*WorldRadius/3;
float wind=1-smoothstep(WindWidth*.5-aa,WindWidth*.5+aa,stripeDistance);
float arcs=smoothstep(-.65,-.15,sin(angle*3+r/WorldRadius*1.2));
wind*=arcs*smoothstep(.12,.22,r/WorldRadius)*(1-smoothstep(.88,.95,r/WorldRadius))*WindOpacity;
float3 color=lerp(lerp(Tint.rgb,OutlineColor.rgb,dark),Tint.rgb,white);
// Receiver selection excludes architecture in the review fixture. Do not slope-clip
// accepted ground: that cuts holes in rubble and short wooden-board edges.
return float4(color,inside*Strength*max(wind,max(dark*.86,white*.96)));'''
node=M.create_material_expression(mat,u.MaterialExpressionCustom,0,0);node.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4,code=code))
for name,p in params.items():link(p,'',node,name)
rgb=M.create_material_expression(mat,u.MaterialExpressionComponentMask,300,0);rgb.set_editor_properties(dict(r=True,g=True,b=True,a=False));link(node,'',rgb,'');prop(rgb,'',u.MaterialProperty.MP_BASE_COLOR)
alpha=M.create_material_expression(mat,u.MaterialExpressionComponentMask,300,130);alpha.set_editor_properties(dict(r=False,g=False,b=False,a=True));link(node,'',alpha,'');prop(alpha,'',u.MaterialProperty.MP_OPACITY)
# Identical emissive gain to the existing targeting material at Preview=1.
emit=M.create_material_expression(mat,u.MaterialExpressionMultiply,500,250);emit.set_editor_property('const_b',.18);link(rgb,'',emit,'A');prop(emit,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
u.log('INWARD_BOUNDARY_REVIEW_AUTHORED')
