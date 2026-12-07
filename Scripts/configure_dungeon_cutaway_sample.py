"""Create isolated material variants and one reversible region in the existing dungeon main map."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CutawaySample';out.mkdir(exist_ok=True)
base='/Game/Camera/DungeonCutawaySample'
M=u.MaterialEditingLibrary;A=u.EditorAssetLibrary
inventory=json.loads((out/'inventory.json').read_text(encoding='utf8'))
master_source='/Game/Asset/TheDungeons_MGS/Environments/MasterMaterials/MM_Suraface'
master_path=base+'/M_DungeonCutaway'
assert not A.does_asset_exist(master_path),'Author once; inspect existing sample before replacing'
master=A.duplicate_asset(master_source,master_path);assert master
assert master.get_editor_property('use_material_attributes')
original=M.get_material_property_input_node(master,u.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
output=M.get_material_property_input_node_output_name(master,u.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
assert original
def node(cls,x,y):return M.create_material_expression(master,cls,x,y)
br=node(u.MaterialExpressionBreakMaterialAttributes,1000,0)
assert M.connect_material_expressions(original,output,br,'')
world=node(u.MaterialExpressionWorldPosition,900,700)
custom=node(u.MaterialExpressionCustom,1350,700)
inputs=[]
for name in ['Position','Center','Extent','Height','Fade']:
 inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
custom.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,code='float3 edge = Extent - abs(Position - Center); float inside = saturate(min(edge.x,min(edge.y,edge.z))/80.0); float upper = smoothstep(Height,Height+40.0,Position.z); return 1.0 - saturate(Fade)*inside*upper;'))
assert M.connect_material_expressions(world,'',custom,'Position')
for i,(name,default) in enumerate([('Center',(0,0,0,1)),('Extent',(1000,1000,1000,1)),('Height',-1800.),('Fade',0.)]):
 p=node(u.MaterialExpressionVectorParameter if isinstance(default,tuple) else u.MaterialExpressionScalarParameter,800,900+i*170)
 p.set_editor_property('parameter_name','UmbraCut'+name)
 p.set_editor_property('default_value',u.LinearColor(*default) if isinstance(default,tuple) else default)
 assert M.connect_material_expressions(p,'',custom,name)
dither=node(u.MaterialExpressionMaterialFunctionCall,1600,650)
dither.set_editor_property('material_function',u.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'))
inputs=M.get_material_expression_input_names(dither)
assert M.connect_material_expressions(custom,'',dither,str(inputs[0]))
shadow=node(u.MaterialExpressionShadowReplace,1750,650)
assert M.connect_material_expressions(dither,'',shadow,'Default')
assert M.connect_material_expressions(br,'OpacityMask',shadow,'Shadow')
assert u.UmbraCutawayEditorLibrary.connect_sample_opacity_mask(master,shadow)
master.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
M.recompile_material(master);assert A.save_loaded_asset(master)
cache={master_source+'.MM_Suraface':master};sources={}
def variant(path):
 if path in cache:return cache[path]
 source=u.load_asset(path);assert isinstance(source,u.MaterialInstanceConstant),path
 parent=source.get_editor_property('parent');newparent=variant(parent.get_path_name())
 dest=base+'/Instances/'+source.get_name()
 obj=A.duplicate_asset(source.get_path_name(),dest);assert obj
 M.set_material_instance_parent(obj,newparent);M.update_material_instance(obj)
 assert A.save_loaded_asset(obj)
 cache[path]=obj
 return obj
for row in inventory['components']:
 if not any(x in row['mesh'] for x in ['Rock','Cliff','Stalactite','TombWall','Ceiling','Roof','Column','Trim']):continue
 for chain in row['materials']:
  if len(chain)>1 and master_source+'.MM_Suraface' in chain:sources[chain[0]]=variant(chain[0])
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not any(isinstance(a,u.UmbraCutawayRegion) for a in actors.get_all_level_actors())
region=actors.spawn_actor_from_class(u.UmbraCutawayRegion,u.Vector(-32000,-26050,-250))
region.set_actor_label('Umbra_Cutaway_EntranceCave_Sample')
region.set_folder_path('Umbra/Camera')
region.region.set_box_extent(u.Vector(2500,3150,2250),False)
region.set_editor_property('cut_height',-1800.)
region.set_editor_property('material_variants',{u.load_asset(k):v for k,v in sources.items()})
assert A.save_loaded_asset(E.get_editor_world(),False)
(out/'authored.json').write_text(json.dumps(dict(materials={k:v.get_path_name() for k,v in sources.items()},actor=region.get_path_name(),center=[-32000,-26050,-250],extent=[2500,3150,2250],height=-1800),indent=2),encoding='utf8')
