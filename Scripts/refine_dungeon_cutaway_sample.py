"""Replace the rejected broad rock slice with a feathered camera-to-player window."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CutawaySample'
base='/Game/Camera/DungeonCutawaySample';A=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
master=u.load_asset(base+'/M_DungeonCutaway');assert master
custom=next(x for x in M.get_material_expressions(master) if isinstance(x,u.MaterialExpressionCustom) and 'float3 edge' in x.get_editor_property('code'))
inputs=list(custom.get_editor_property('inputs'))
for name in ['Camera','Focus','WholeRoof']:
 if not any(str(x.get_editor_property('input_name'))==name for x in inputs):
  item=u.CustomInput();item.set_editor_property('input_name',name);inputs.append(item)
custom.set_editor_property('inputs',inputs)
for i,name in enumerate(['Camera','Focus','WholeRoof']):
 cls=u.MaterialExpressionScalarParameter if name=='WholeRoof' else u.MaterialExpressionVectorParameter
 p=next((e for e in M.get_material_expressions(master) if isinstance(e,cls) and str(e.get_editor_property('parameter_name'))=='UmbraCut'+name),None)
 if not p:p=M.create_material_expression(master,cls,800,1600+i*150);p.set_editor_property('parameter_name','UmbraCut'+name)
 assert M.connect_material_expressions(p,'',custom,name)
custom.set_editor_property('code','''float3 edge = Extent - abs(Position - Center);
float inside = saturate(min(edge.x,min(edge.y,edge.z))/80.0);
float roof = WholeRoof * smoothstep(Height,Height+40.0,Position.z);
float3 ray = Focus-Camera;
float depth = dot(Position-Camera,ray)/max(dot(ray,ray),1.0);
float t = saturate(depth);
float radius = lerp(180.0,420.0,t);
float window = 1.0-smoothstep(radius-60.0,radius,length(Position-(Camera+t*ray)));
window *= smoothstep(Focus.z-60.0,Focus.z-20.0,Position.z);
window *= 1.0-smoothstep(1.0,1.08,depth);
return 1.0 - saturate(Fade)*inside*max(roof,window);''')
# The imported rock shell is single-sided; after opening its front surface the back faces
# must remain visible, otherwise the window exposes fog/void instead of the cave interior.
master.set_editor_property('two_sided',True)
M.recompile_material(master);assert A.save_loaded_asset(master)
master_source='/Game/Asset/TheDungeons_MGS/Environments/MasterMaterials/MM_Suraface.MM_Suraface'
cache={master_source:master}
def variant(path):
 if path in cache:return cache[path]
 source=u.load_asset(path);assert isinstance(source,u.MaterialInstanceConstant),path
 parent=variant(source.get_editor_property('parent').get_path_name())
 dest=base+'/Instances/'+source.get_name()
 obj=u.load_asset(dest) if A.does_asset_exist(dest) else A.duplicate_asset(path,dest)
 assert obj
 M.set_material_instance_parent(obj,parent);M.update_material_instance(obj);assert A.save_loaded_asset(obj)
 cache[path]=obj;return obj
sources={}
for row in json.loads((out/'inventory.json').read_text(encoding='utf8'))['components']:
 for chain in row['materials']:
  if len(chain)>1 and master_source in chain:sources[chain[0]]=variant(chain[0])
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
region=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraCutawayRegion))
region.set_editor_property('material_variants',{u.load_asset(k):v for k,v in sources.items()})
assert A.save_loaded_asset(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),False)
(out/'refined.json').write_text(json.dumps(dict(material_variants=len(sources),strategy='roof groups + spatial camera window; preserve low ground and distant cave walls'),indent=2),encoding='utf8')
