"""UE-only visual polish. Only two shared indicator materials are saved; gameplay data is untouched."""
import unreal as u,datetime,shutil,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/AimStyle';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
edit=u.MaterialEditingLibrary
common=[('Preview',0.),('Strength',1.),('Fill',.06),('Invalid',0.),('EdgeWidth',3.),('OutlineWidth',4.),('MarkerSize',32.)]
circle=r'''
float2 p=(UV-.5)*2;
if(Preview<.5){float r=length(p);float aa=max(fwidth(r),.002);float inside=1-smoothstep(1-aa,1+aa,r);float ring=smoothstep(1-LineWidth-aa,1-LineWidth+aa,r);float cross=(1-smoothstep(.025,.045,min(abs(p.x-p.y),abs(p.x+p.y))))*(1-smoothstep(.2,.45,r));return float4(Tint.rgb,inside*saturate(Fill+ring*.85+Invalid*cross*.8));}
p*=WorldRadius;float r=length(p);float depth=WorldRadius-r;float aa=max(fwidth(r),.65);
float inside=saturate(depth/aa);float white=1-smoothstep(EdgeWidth-aa,EdgeWidth+aa,depth);float dark=1-smoothstep(EdgeWidth+OutlineWidth-aa,EdgeWidth+OutlineWidth+aa,depth);
float scale=min(1,WorldRadius/150);float size=MarkerSize*scale;float2 q=p/max(size,1);float qr=length(q);float glyph=0;float shadow=0;
if(ShowMarker>.5){
 if(Invalid>.5){float d=min(abs(q.x-q.y),abs(q.x+q.y))*.7071;float box=1-smoothstep(.78,.88,max(abs(q.x),abs(q.y)));glyph=(1-smoothstep(.065,.10,d))*box;shadow=(1-smoothstep(.15,.19,d))*box;}
 else {float ring=abs(qr-.55);float tick=min(abs(q.x),abs(q.y));float span=max(abs(q.x),abs(q.y));float ticks=smoothstep(.70,.75,span)*(1-smoothstep(.97,1.03,span));glyph=max(1-smoothstep(.045,.075,ring),(1-smoothstep(.04,.075,tick))*ticks);shadow=max(1-smoothstep(.13,.17,ring),(1-smoothstep(.13,.17,tick))*ticks);glyph=max(glyph,1-smoothstep(.07,.11,qr));shadow=max(shadow,1-smoothstep(.17,.20,qr));}
}
white=max(white,glyph);dark=max(dark,shadow);float3 color=lerp(lerp(Tint.rgb,OutlineColor.rgb,dark),Tint.rgb,white);return float4(color,inside*Strength*max(Fill,max(dark*.86,white*.96)));
'''
direction=r'''
float2 d=Position.xy-ShapeOrigin.xy;float2 f=normalize(ShapeForward.xy+float2(.000001,0));float x=dot(d,f);float y=dot(d,float2(-f.y,f.x));float r=length(d);float angle=abs(atan2(y,x));
float depth=Shape>.5 ? min(min(x,Length-x),HalfWidth-abs(y)) : min(Radius-r,(HalfAngle-angle)*r);
if(Preview<.5){float inside=step(0,depth);float edge=1-step(3,depth);if(Wave>.5)return float4(Tint.rgb,inside*step(x,Front)*step(max(0,Front-30),x)*.8);return float4(Tint.rgb,inside*saturate(Fill+edge*.85));}
float aa=max(fwidth(depth),.65);float inside=saturate(depth/aa);float white=1-smoothstep(EdgeWidth-aa,EdgeWidth+aa,depth);float dark=1-smoothstep(EdgeWidth+OutlineWidth-aa,EdgeWidth+OutlineWidth+aa,depth);
float tip=Shape>.5 ? Length-EdgeWidth-OutlineWidth-12 : Radius*.76;
float head=Shape>.5 ? min(65,Length*.18) : Radius*.18;
float width=Shape>.5 ? min(50,HalfWidth*.60) : Radius*.17;
float glyph=0;float shadow=0;
if(Invalid>.5){float2 q=float2(x-(Shape>.5 ? Length*.65 : Radius*.50),y)/max(MarkerSize,1);float cd=min(abs(q.x-q.y),abs(q.x+q.y))*.7071;float box=1-smoothstep(.78,.88,max(abs(q.x),abs(q.y)));glyph=(1-smoothstep(.065,.10,cd))*box;shadow=(1-smoothstep(.15,.19,cd))*box;}
else {float slope=width/max(head,1);float hd=abs(abs(y)-(tip-x)*slope)/sqrt(1+slope*slope);float hs=step(tip-head,x)*step(x,tip);float ss=step(tip-2*head,x)*step(x,tip-head*.35);glyph=max((1-smoothstep(1.5,3.0,hd))*hs,(1-smoothstep(1.5,3.0,abs(y)))*ss);shadow=max((1-smoothstep(5,6.5,hd))*hs,(1-smoothstep(5,6.5,abs(y)))*ss);}
white=max(white,glyph);dark=max(dark,shadow);float3 color=lerp(lerp(Tint.rgb,OutlineColor.rgb,dark),Tint.rgb,white);return float4(color,inside*Strength*max(Fill,max(dark*.86,white*.96)));
'''
def build(name,code,scalars,vectors,position_name,position_class):
 mat=u.load_asset('/Game/Skills/TargetingPrototype/'+name);assert isinstance(mat,u.Material)
 src=root/'Content/Skills/TargetingPrototype'/(name+'.uasset');dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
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
colors=[('Tint',u.LinearColor(1,1,1,1)),('OutlineColor',u.LinearColor(.006,.006,.006,1))]
build('M_TargetCircle',circle,common+[('WorldRadius',300.),('ShowMarker',0.),('LineWidth',.015)],colors,'UV',u.MaterialExpressionTextureCoordinate)
build('M_TargetDirection',direction,common+[('Radius',300.),('HalfAngle',1.04719755),('Length',800.),('HalfWidth',100.),('Shape',0.),('Wave',0.),('Front',0.)],colors+[('ShapeOrigin',u.LinearColor(0,0,0,0)),('ShapeForward',u.LinearColor(1,0,0,0))],'Position',u.MaterialExpressionWorldPosition)
(out/'configuration.json').write_text(json.dumps(dict(backup=str(backup),materials=['M_TargetCircle','M_TargetDirection']),indent=2),encoding='utf-8');u.log('AIM_STYLE_CONFIGURED')


