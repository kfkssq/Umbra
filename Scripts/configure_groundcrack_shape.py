"""UE-only: create composite crater/crack preview and configure the actual leap DA."""
import unreal as u,datetime,shutil,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/GroundCrackShape';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');edit=u.MaterialEditingLibrary
def build(name,code,scalars,vectors,position_name,position_class):
 mat=u.load_asset('/Game/Skills/TargetingPrototype/'+name) if u.EditorAssetLibrary.does_asset_exist('/Game/Skills/TargetingPrototype/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Skills/TargetingPrototype',u.Material,u.MaterialFactoryNew());assert isinstance(mat,u.Material)
 src=root/'Content/Skills/TargetingPrototype'/(name+'.uasset');dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst) if src.exists() else None
 edit.delete_all_material_expressions(mat);mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=u.BlendMode.BLEND_TRANSLUCENT))
 names=[position_name]+[n for n,v in scalars]+[n for n,v in vectors];inputs=[]
 for n in names:
  i=u.CustomInput();i.set_editor_property('input_name',n);inputs.append(i)
 custom=edit.create_material_expression(mat,u.MaterialExpressionCustom,0,0);custom.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4,code=code))
 pos=edit.create_material_expression(mat,position_class,-900,0);edit.connect_material_expressions(pos,'',custom,position_name)
 params={}
 for j,(n,v) in enumerate(scalars):
  node=edit.create_material_expression(mat,u.MaterialExpressionScalarParameter,-600,100+j*85);node.set_editor_properties(dict(parameter_name=n,default_value=v));edit.connect_material_expressions(node,'',custom,n);params[n]=node
 for j,(n,v) in enumerate(vectors):
  node=edit.create_material_expression(mat,u.MaterialExpressionVectorParameter,-950,100+j*100);node.set_editor_properties(dict(parameter_name=n,default_value=v));edit.connect_material_expressions(node,'',custom,n)
 rgb=edit.create_material_expression(mat,u.MaterialExpressionComponentMask,300,0);rgb.set_editor_properties(dict(r=True,g=True,b=True,a=False));assert edit.connect_material_expressions(custom,'',rgb,'')
 alpha=edit.create_material_expression(mat,u.MaterialExpressionComponentMask,300,180);alpha.set_editor_properties(dict(r=False,g=False,b=False,a=True));assert edit.connect_material_expressions(custom,'',alpha,'');edit.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
 base=edit.create_material_expression(mat,u.MaterialExpressionMultiply,600,0);edit.connect_material_expressions(rgb,'',base,'A');edit.connect_material_expressions(params['Preview'],'',base,'B');edit.connect_material_property(base,'',u.MaterialProperty.MP_BASE_COLOR)
 em=edit.create_material_expression(mat,u.MaterialExpressionCustom,600,200);ei=[]
 for n in ['Color','Preview']:
  i=u.CustomInput();i.set_editor_property('input_name',n);ei.append(i)
 em.set_editor_properties(dict(inputs=ei,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code='return Color.rgb * lerp(1.0,0.18,Preview);'))
 edit.connect_material_expressions(rgb,'',em,'Color');edit.connect_material_expressions(params['Preview'],'',em,'Preview');edit.connect_material_property(em,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 edit.recompile_material(mat);assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
code=r'''
float2 d=Position.xy-ShapeOrigin.xy;
float2 f=normalize(ShapeForward.xy+float2(.000001,0));
float x=dot(d,f), y=dot(d,float2(-f.y,f.x));
float circle=Radius-length(d);
float rectangle=min(min(x,Length-x),HalfWidth-abs(y));
float depth=max(circle,rectangle);
float aa=max(fwidth(depth),.65);
float inside=saturate(depth/aa);
float white=1-smoothstep(3-aa,3+aa,depth);
float dark=1-smoothstep(7-aa,7+aa,depth);
float2 q=d/32;float glyph=0,shadow=0;
if(Invalid>.5){float cd=min(abs(q.x-q.y),abs(q.x+q.y))*.7071;float box=1-smoothstep(.78,.88,max(abs(q.x),abs(q.y)));glyph=(1-smoothstep(.065,.10,cd))*box;shadow=(1-smoothstep(.15,.19,cd))*box;}
else {float ring=abs(length(q)-.55);glyph=1-smoothstep(.045,.075,ring);shadow=1-smoothstep(.13,.17,ring);float tip=Length-24;float hd=abs(abs(y)-(tip-x)*.7)/1.22;float hs=step(tip-60,x)*step(x,tip);glyph=max(glyph,(1-smoothstep(1.5,3,hd))*hs);shadow=max(shadow,(1-smoothstep(5,6.5,hd))*hs);}
white=max(white,glyph);dark=max(dark,shadow);
float3 color=lerp(lerp(Tint.rgb,OutlineColor.rgb,dark),Tint.rgb,white);
return float4(color,inside*max(.03,max(dark*.86,white*.96)));
'''
colors=[('Tint',u.LinearColor(1,1,1,1)),('OutlineColor',u.LinearColor(.006,.006,.006,1)),('ShapeOrigin',u.LinearColor(0,0,0,0)),('ShapeForward',u.LinearColor(1,0,0,0))]
build('M_TargetGroundCrack',code,[('Preview',1.),('Invalid',0.),('Radius',150.),('Length',900.),('HalfWidth',128.)],colors,'Position',u.MaterialExpressionWorldPosition)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');assert d
src=root/'Content/Skills/Greystone/DA_LeapSlam.uasset';backup.mkdir(parents=True,exist_ok=True);shutil.copy2(src,backup/src.name)
d.set_editor_properties(dict(leap_ground_crack=True,leap_rock_smash=False,radius=150.,leap_crack_length=900.,leap_crack_half_width=128.,leap_contact_offset=u.Vector(206,32,0),leap_impact_indicator_material=u.load_asset('/Game/Skills/TargetingPrototype/M_TargetGroundCrack')))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(radius=150,length=900,half_width=128,contact_offset=[206,32,0],backup=str(backup)),indent=2),encoding='utf8')
u.log('GROUND_CRACK_SHAPE_CONFIGURED')
