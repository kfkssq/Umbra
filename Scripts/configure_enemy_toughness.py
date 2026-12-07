"""Author only the world enemy WBP and its project-owned UI overlay material."""
import unreal as u
from pathlib import Path
import hashlib,json,gc

def main():
 root=Path(u.Paths.project_content_dir()).resolve()/'UI'
 out=Path(u.Paths.project_saved_dir()).resolve()/'ToughnessPolish';out.mkdir(exist_ok=True)
 def hashes():return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*.uasset')}
 before=hashes();(out/'ui_before.json').write_text(json.dumps(before,indent=2),encoding='utf8')
 path='/Game/UI/Enemy/M_EnemyToughnessOverlay'
 material=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_EnemyToughnessOverlay','/Game/UI/Enemy',u.Material,u.MaterialFactoryNew())
 assert material
 material.set_editor_property('material_domain',u.MaterialDomain.MD_UI)
 material.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 m=u.MaterialEditingLibrary;m.delete_all_material_expressions(material)
 uv=m.create_material_expression(material,u.MaterialExpressionTextureCoordinate,-600,-100)
 fill=m.create_material_expression(material,u.MaterialExpressionScalarParameter,-600,0);fill.set_editor_property('parameter_name','Fill');fill.set_editor_property('default_value',1.)
 layers=m.create_material_expression(material,u.MaterialExpressionScalarParameter,-600,100);layers.set_editor_property('parameter_name','Layers');layers.set_editor_property('default_value',1.)
 shader=m.create_material_expression(material,u.MaterialExpressionCustom,-250,0)
 shader.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT4)
 inputs=[]
 for n in ['UV','Fill','Layers']:
  entry=u.CustomInput();entry.set_editor_property('input_name',n);inputs.append(entry)
 shader.set_editor_property('inputs',inputs)
 shader.set_editor_property('code','''
// A translucent blue sheath: the red life remains readable through its centre.
float cover = (1.0-smoothstep(Fill-0.003,Fill+0.003,UV.x))*step(0.00001,Fill);
float yEdge = min(UV.y,1.0-UV.y);
float rim = 1.0-smoothstep(0.06,0.25,yEdge);
float front = (1.0-smoothstep(0.0,0.014,abs(UV.x-Fill)))*step(Fill,0.999);
float left = 1.0-smoothstep(0.0,0.014,UV.x);
float sheen = exp(-pow((UV.y-0.23)*7.0,2.0));
float edge = max(rim,max(front,left));
float grain = sin(UV.x*181.0+sin(UV.x*37.0)*3.0+UV.y*13.0)*0.015;
float3 silver = lerp(float3(0.05,0.20,0.43),float3(0.16,0.58,1.0),edge);
silver += sheen*float3(0.07,0.10,0.13)+grain;
// Tiny bright notches along the upper edge show additional full layers (up to 15).
float cell = floor(UV.x*36.0);
float pip = step(cell,Layers-2.0)*step(0.0,Layers-2.0)*(1.0-step(0.52,frac(UV.x*36.0)))*(1.0-step(0.20,UV.y));
return float4(saturate(silver+pip*0.35),cover*saturate(0.40+edge*0.57+sheen*0.09+pip*0.3));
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
 assert u.UmbraSkillEditorLibrary.configure_enemy_toughness_ui(material)
 # Separate hollow frame: authored through the editor, never a black backing panel.
 frame_path='/Game/UI/Enemy/M_EnemyVitalsFrame'
 frame=u.load_asset(frame_path) if u.EditorAssetLibrary.does_asset_exist(frame_path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_EnemyVitalsFrame','/Game/UI/Enemy',u.Material,u.MaterialFactoryNew())
 frame.set_editor_property('material_domain',u.MaterialDomain.MD_UI)
 frame.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 m.delete_all_material_expressions(frame)
 fuv=m.create_material_expression(frame,u.MaterialExpressionTextureCoordinate,-500,0)
 fs=m.create_material_expression(frame,u.MaterialExpressionCustom,-250,0)
 fs.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT4)
 fi=u.CustomInput();fi.set_editor_property('input_name','UV');fs.set_editor_property('inputs',[fi])
 fs.set_editor_property('code','''
float2 p=UV*float2(144.0,18.0);
float x=min(p.x,144.0-p.x), y=min(p.y,18.0-p.y);
// Chamfered iron silhouette, bevelled rails and restrained spear-like end caps.
float outer=smoothstep(0.0,0.65,min(y-1.0,x-abs(p.y-9.0)*0.65));
float inner=smoothstep(0.0,0.55,min(x-6.0,y-4.0));
float ring=outer*(1.0-inner);
float bevel=smoothstep(1.35,2.1,y)*(1.0-smoothstep(3.1,4.0,y));
float upper=1.0-step(9.0,p.y);
float3 iron=lerp(float3(0.045,0.043,0.041),float3(0.34,0.32,0.27),bevel);
iron+=bevel*upper*float3(0.16,0.17,0.17);
float cap=(1.0-smoothstep(4.5,6.0,x))*smoothstep(0.5,1.4,x);
iron=lerp(iron,float3(0.37,0.36,0.32)*(0.65+upper*0.35),cap);
float etch=1.0-smoothstep(0.2,0.8,abs(x-(1.3+abs(p.y-9.0)*0.65)));
iron+=cap*etch*0.12;
return float4(iron,ring);
''')
 assert m.connect_material_expressions(fuv,'',fs,'UV')
 for is_alpha,prop in [(False,u.MaterialProperty.MP_EMISSIVE_COLOR),(True,u.MaterialProperty.MP_OPACITY)]:
  mask=m.create_material_expression(frame,u.MaterialExpressionComponentMask,0,100 if is_alpha else -100)
  for n in ['r','g','b','a']:mask.set_editor_property(n,(n=='a')==is_alpha)
  assert m.connect_material_expressions(fs,'',mask,'')
  assert m.connect_material_property(mask,'',prop)
 m.recompile_material(frame);assert u.EditorAssetLibrary.save_loaded_asset(frame,False)
 bp=u.load_asset('/Game/UI/Enemy/WBP_EnemyHealthBar_01')
 widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
 border=widgets['EnemyVitalsFrame'];border.set_brush_from_material(frame)
 # The base helper starts with a RoundedBox brush; that draw mode ignores custom frame geometry.
 brush=border.get_editor_property('background');brush.set_editor_property('draw_as',u.SlateBrushDrawType.IMAGE)
 brush.set_editor_property('tint_color',u.SlateColor(specified_color=u.LinearColor(1,1,1,1)))
 border.set_brush(brush)
 border.set_padding(u.Margin(left=6,top=4,right=6,bottom=4))
 root_widget=border.get_parent();root_widget.set_height_override(18.)
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 assert 'ToughnessOverlay' in widgets
 assert 'PhysicalResilienceBar' not in widgets and 'MagicalToleranceBar' not in widgets
 assert widgets['ToughnessOverlay'].get_editor_property('brush').resource_object==material
 after=hashes();changed=[p for p in after if before.get(p)!=after[p]]
 assert set(changed)<= {'Enemy/WBP_EnemyHealthBar_01.uasset','Enemy/M_EnemyToughnessOverlay.uasset','Enemy/M_EnemyVitalsFrame.uasset'},changed
 (out/'configure.json').write_text(json.dumps(dict(result='passed',changed=changed),indent=2),encoding='utf8')
 u.log('TOUGHNESS_CONFIGURE_PASSED')

main();gc.collect()
