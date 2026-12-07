"""Desaturate and bound emission in project copies, preserving the original arrow silhouette."""
import unreal as u,json,hashlib,os
from pathlib import Path
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;L=u.UmbraArrowVisualAuthoring
root='/Game/Skills/Rogue/ArrowComparison/Neutral'
cache={};report={}
def neutral(old):
 if 'blood' in old.get_path_name().lower():return old
 if old in cache:return cache[old]
 name=old.get_name()+'_'+hashlib.sha1(old.get_path_name().encode()).hexdigest()[:8]
 dest=root+'/'+name
 if E.does_asset_exist(dest):
  cache[old]=u.load_asset(dest);return cache[old]
 new=E.duplicate_asset(old.get_path_name().split('.')[0],dest)
 assert new
 cache[old]=new
 if isinstance(old,u.MaterialInstanceConstant):
  M.set_material_instance_parent(new,neutral(old.get_editor_property('parent')))
 elif isinstance(old,u.Material):
  for prop in [u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_BASE_COLOR]:
   source=M.get_material_property_input_node(new,prop)
   if not source:continue
   output=M.get_material_property_input_node_output_name(new,prop)
   gray=M.create_material_expression(new,u.MaterialExpressionCustom,800,0)
   rgb=u.CustomInput();rgb.set_editor_property('input_name','RGB')
   gray.set_editor_properties(dict(inputs=[rgb],output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code='float l=saturate(dot(RGB,float3(.2126,.7152,.0722))); return float3(l,l,l)*.6;'))
   outputs=M.get_material_expression_output_names(source)
   if output not in outputs:output=outputs[0] if outputs else ''
   assert M.connect_material_expressions(source,output,gray,'RGB'),str((source,output,outputs))
   assert M.connect_material_property(gray,'',prop)
  M.recompile_material(new)
 else:raise RuntimeError('unsupported material '+str(old))
 assert E.save_loaded_asset(new,False)
 return new
for suffix in ['Arrow','Hit_Arrow']:
 src='/Game/Asset/ProjectileHitVFX/NS/NS_'+suffix
 dst=root+'/NS_'+suffix+'_Neutral'
 system=u.load_asset(dst) or E.duplicate_asset(src,dst);assert system
 pairs={m:neutral(m) for m in L.get_materials(u.load_asset(src))}
 assert pairs and L.remap_materials(system,pairs)
 remaining=[m.get_path_name() for m in L.get_materials(system) if not m.get_path_name().startswith(root) and 'blood' not in m.get_path_name().lower()]
 assert not remaining,'Unmapped material fallback: '+str(remaining)
 assert E.save_loaded_asset(system,False)
 report[suffix]={'system':dst,'materials':{k.get_path_name():v.get_path_name() for k,v in pairs.items()},'after_materials':[m.get_path_name() for m in L.get_materials(system)]}
for name in ['RapidFire','PenetratingShot']:
 d=u.load_asset('/Game/Skills/Rogue/DA_'+name)
 v=d.arrow_base_visual
 # Keep the physical streak distinct from the pale arrow silhouette on the prototype floor.
 v.set_editor_property('trail_color',u.LinearColor(.06,.075,.09,1))
 v.set_editor_property('trail_width',9. if name=='RapidFire' else 16.)
 if name=='PenetratingShot':v.set_editor_property('flight',u.load_asset(root+'/NS_Arrow_Neutral'))
 v.set_editor_property('impact',u.load_asset(root+'/NS_Hit_Arrow_Neutral'))
 # Remove the ineffective hue-only correction. Material copies now own neutral output.
 fp=v.flight_float_parameters;fp.pop('User._ColorHue',None);v.set_editor_property('flight_float_parameters',fp)
 cp=v.flight_color_parameters;cp.pop('User.MainColor',None);v.set_editor_property('flight_color_parameters',cp)
 d.set_editor_property('arrow_base_visual',v);assert E.save_loaded_asset(d,False)
(Path(u.Paths.project_saved_dir())/'RogueTrailPolish/neutral.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if os.environ.get('UMBRA_RECORD_NEUTRAL_AFTER')=='1':
 script=Path(u.Paths.project_dir())/'Scripts/record_rogue_arrow_comparison.py'
 exec(compile(script.read_text(encoding='utf8'),str(script),'exec'),{})
else:u.SystemLibrary.quit_editor()
