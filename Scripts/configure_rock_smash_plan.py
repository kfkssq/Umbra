"""UE-only simplified RockSmash indicator and 900cm/800cm leap tuning. Preserve impact damage/timing."""
import unreal as u,datetime,shutil,json,math
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RockSmashPlan';out.mkdir(exist_ok=True)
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
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash');sub=u.get_editor_subsystem(u.EditorActorSubsystem);a=sub.spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,-5000));rocks=[];cracks=[]
try:
 for c in a.get_components_by_class(u.DecalComponent):
  p=c.relative_location
  if c.get_name().startswith('Decal_Center_outer'):
   size=c.decal_size;s=c.relative_scale3d;rocks.append([p.x,p.y,max(size.y*abs(s.y),size.z*abs(s.z))])
  elif c.get_name().startswith('Decal_Crack_'):cracks.append([p.x,p.y])
finally:sub.destroy_actor(a)
assert len(cracks)==3 and len(rocks)==11
rock_array=','.join('float3(%.6f,%.6f,%.6f)'%tuple(p) for p in rocks)
crack_array=','.join('float2(%.6f,%.6f)'%tuple(p) for p in cracks)

code=r'''
float2 f=normalize(ShapeForward.xy+float2(.000001,0));
float2 delta=Position.xy-ShapeOrigin.xy;
float scale=max(PresentationScale,.01);
float2 p=float2(dot(delta,f),dot(delta,float2(-f.y,f.x)))/scale;
float r=length(p),outer=WorldRadius/scale,aa=max(fwidth(r),.7);
float inside=1-smoothstep(outer-aa,outer+aa,r);
// Clear primary impact circle; secondary regions deliberately subdued.
float pit=1-smoothstep(PitRadius-aa,PitRadius+aa,r);
float pitEdge=1-smoothstep(3,3+aa,abs(r-PitRadius));
float ring=smoothstep(RingInner-aa,RingInner+aa,r)*inside;
float ringEdge=max(1-smoothstep(1.5,1.5+aa,abs(r-RingInner)),1-smoothstep(1.5,1.5+aa,abs(r-outer)));
float opacity=max(pit*.13,max(pitEdge*.95,max(ring*.035,ringEdge*.22)));
float2 paths[3]={CRACK_ARRAY};
[unroll] for(int i=0;i<3;i++){
 float2 dir=normalize(paths[i]),side=float2(-dir.y,dir.x);
 float along=dot(p,dir);
 float end=length(paths[i])*1.88;
 float sd=max(max(130-along,along-end),abs(dot(p,side))-CrackHalfWidth);
 float strip=1-smoothstep(-aa,aa,sd);
 float border=1-smoothstep(1.2,1.2+aa,abs(sd));
 opacity=max(opacity,max(strip*.065,border*.25));
}
if(Invalid>.5){float2 q=p/36;float cross=min(abs(q.x-q.y),abs(q.x+q.y))*.7071;float mask=1-smoothstep(.8,1,max(abs(q.x),abs(q.y)));opacity=max(opacity,(1-smoothstep(.07,.14,cross))*mask);}
return float4(Tint.rgb,inside*opacity);
'''
code=code.replace('CRACK_ARRAY',crack_array)

colors=[('Tint',u.LinearColor(1,1,1,1)),('OutlineColor',u.LinearColor(.006,.006,.006,1)),('ShapeOrigin',u.LinearColor(0,0,0,0)),('ShapeForward',u.LinearColor(1,0,0,0))]
build('M_TargetRockSmash',code,[('Preview',1.),('Invalid',0.),('WorldRadius',590.),('PresentationScale',1.),('PitRadius',150.),('CrackHalfWidth',25.),('RingInner',300.)],colors,'Position',u.MaterialExpressionWorldPosition)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');assert d.leap_rock_smash
backup.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'Content/Skills/Greystone/DA_LeapSlam.uasset',backup/'DA_LeapSlam.uasset')
d.set_editor_properties(dict(leap_distance=900.,target_leap_min_height=300.,leap_height=800.,distance_scaled_leap=True));d.set_editor_property('leap_impact_indicator_material',u.load_asset('/Game/Skills/TargetingPrototype/M_TargetRockSmash'));d.set_editor_property('description','选择落点跃起下砸，依次对中心坑、展开的裂痕和外侧岩石圈造成伤害，岩石迸发时将圈内敌人向四周击飞。');assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'layout.json').write_text(json.dumps(dict(rocks=rocks,cracks=cracks,radius=d.radius,leap_range=d.leap_distance,min_height=d.target_leap_min_height,max_height=d.leap_height,backup=str(backup)),indent=2),encoding='utf8')
u.log('ROCK_SMASH_PLAN_CONFIGURED')


