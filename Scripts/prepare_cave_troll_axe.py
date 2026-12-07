"""Create a project material from original axe textures; inspect unmodified geometry."""
import unreal as u,json,sys
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();sys.path.insert(0,str(P/'Scripts'))
from cave_troll_geometry import vertices
E=u.EditorAssetLibrary;folder='/Game/Enemies/CaveTroll/Boss/Repair';path=folder+'/M_CaveTrollStoneAxe'
m=u.load_asset(path)
if not m:
 m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_CaveTrollStoneAxe',folder,u.Material,u.MaterialFactoryNew())
 for index,(suffix,prop,sampler) in enumerate([('BaseColor',u.MaterialProperty.MP_BASE_COLOR,u.MaterialSamplerType.SAMPLERTYPE_COLOR),('Normal',u.MaterialProperty.MP_NORMAL,u.MaterialSamplerType.SAMPLERTYPE_NORMAL),('Roughness',u.MaterialProperty.MP_ROUGHNESS,u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),('Metallic',u.MaterialProperty.MP_METALLIC,u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)]):
  tex=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/Textures/Stone_axe/T_Stone_axe_'+suffix);assert tex
  node=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionTextureSample,-400,index*220)
  node.set_editor_properties(dict(texture=tex,sampler_type=sampler))
  assert u.MaterialEditingLibrary.connect_material_property(node,'RGB' if suffix in ['BaseColor','Normal'] else 'R',prop)
 u.MaterialEditingLibrary.recompile_material(m);assert E.save_loaded_asset(m,False)
for prop in [u.MaterialProperty.MP_ROUGHNESS,u.MaterialProperty.MP_METALLIC]:
 node=u.MaterialEditingLibrary.get_material_property_input_node(m,prop)
 node.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE)
u.MaterialEditingLibrary.recompile_material(m);assert E.save_loaded_asset(m,False)
mesh=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe');v=vertices(mesh)
rows=[]
for low in range(-110,110,20):
 points=[p for p in v if low<=p.y<low+20]
 if points:rows.append(dict(y=[low,low+20],count=len(points),x=[min(p.x for p in points),max(p.x for p in points)],z=[min(p.z for p in points),max(p.z for p in points)]))
(P/'Saved/TrollGolemImport/Axe/geometry.json').write_text(json.dumps(dict(material=path,slices=rows),indent=2),encoding='utf8')
