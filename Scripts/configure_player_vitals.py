"""Cool-silver player shield; preserve original health, resource, enemy and vendor assets."""
import unreal as u
from pathlib import Path
import hashlib,json

def main(material_only=False):
 root=Path(u.Paths.project_content_dir()).resolve()/'UI'
 out=Path(u.Paths.project_saved_dir()).resolve()/'PlayerVitals';out.mkdir(exist_ok=True)
 def hashes():return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*.uasset')}
 before=hashes()
 path='/Game/UI/HUD/M_PlayerShieldOverlay'
 material=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_PlayerShieldOverlay','/Game/UI/HUD',u.Material,u.MaterialFactoryNew())
 assert material
 material.set_editor_property('material_domain',u.MaterialDomain.MD_UI)
 material.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 m=u.MaterialEditingLibrary;m.delete_all_material_expressions(material)
 uv=m.create_material_expression(material,u.MaterialExpressionTextureCoordinate,-600,-100)
 fill=m.create_material_expression(material,u.MaterialExpressionScalarParameter,-600,0);fill.set_editor_property('parameter_name','Fill');fill.set_editor_property('default_value',0.)
 layers=m.create_material_expression(material,u.MaterialExpressionScalarParameter,-600,100);layers.set_editor_property('parameter_name','Layers');layers.set_editor_property('default_value',1.)
 shader=m.create_material_expression(material,u.MaterialExpressionCustom,-250,0)
 shader.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT4)
 inputs=[]
 for n in ['UV','Fill','Layers']:
  entry=u.CustomInput();entry.set_editor_property('input_name',n);inputs.append(entry)
 shader.set_editor_property('inputs',inputs)
 shader.set_editor_property('code','''
// Linear-space cool silver suppresses green bleed without bloom or temporal inputs.
float2 px = max(fwidth(UV),float2(0.00001,0.00001));
float cover = (1.0-smoothstep(Fill-px.x*0.5,Fill+px.x*0.5,UV.x))*step(0.00001,Fill);
float rim = 1.0-smoothstep(0.5,1.5,min(UV.y,1.0-UV.y)/px.y);
float distanceToFront = max(0.0,Fill-UV.x)/px.x;
float front = (1.0-smoothstep(1.0,2.0,distanceToFront))*step(Fill,0.9999);
float darkEdge = (1.0-smoothstep(0.25,0.9,distanceToFront))*step(Fill,0.9999);
float left = 1.0-smoothstep(0.5,1.5,UV.x/px.x);
float edge = max(rim,max(front,left));
// Pixel-space, antialiased diagonal hatching stays sparse at the thin HUD height.
float hatchPhase = frac((UV.x/px.x+UV.y/px.y)/14.0);
float hatchDistance = min(hatchPhase,1.0-hatchPhase)*14.0;
float hatch = 1.0-smoothstep(0.35,1.15,hatchDistance);
float3 body = float3(0.250,0.337,0.402)+hatch*0.025;
float3 grey = lerp(body,float3(0.440,0.520,0.570),edge);
grey = lerp(grey,float3(0.034,0.044,0.051),darkEdge);
return float4(grey,cover*lerp(0.92,0.96,edge));
''')
 for node,name in [(uv,'UV'),(fill,'Fill'),(layers,'Layers')]:assert m.connect_material_expressions(node,'',shader,name)
 rgb=m.create_material_expression(material,u.MaterialExpressionComponentMask,0,-100)
 alpha=m.create_material_expression(material,u.MaterialExpressionComponentMask,0,100)
 for n in ['r','g','b','a']:
  rgb.set_editor_property(n,n!='a');alpha.set_editor_property(n,n=='a')
 assert m.connect_material_expressions(shader,'',rgb,'')
 assert m.connect_material_expressions(shader,'',alpha,'')
 assert m.connect_material_property(rgb,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 assert m.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
 m.recompile_material(material)
 assert u.EditorAssetLibrary.save_loaded_asset(material,False)
 if not material_only: assert u.UmbraSkillEditorLibrary.configure_player_vitals(material)
 after=hashes();changed=[p for p,h in after.items() if before.get(p)!=h]
 allowed={'HUD/M_PlayerShieldOverlay.uasset','HUD/WBP_PlayerHealthBar.uasset','HUD/WBP_PlayerResourceBar.uasset','HUD/WBP_PlayerStatusBar.uasset','HUD/WBP_PlayerHUDGroup.uasset'}
 if material_only: allowed={'HUD/M_PlayerShieldOverlay.uasset'}
 assert set(changed)<=allowed,changed
 (out/('matte-authoring.json' if material_only else 'authoring.json')).write_text(json.dumps({'result':'passed','changed':changed},indent=2),encoding='utf8')
if __name__ == '__main__':
 main()
 u.SystemLibrary.quit_editor()
