"""Read-only component/material inventory around the existing dungeon spawn."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CutawaySample';out.mkdir(exist_ok=True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
A=u.get_editor_subsystem(u.EditorActorSubsystem)
actors=list(A.get_all_level_actors())
start=next(a.get_actor_location() for a in actors if isinstance(a,u.PlayerStart))
rows=[]
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or isinstance(c,u.InstancedStaticMeshComponent):continue
  o,e,_=u.SystemLibrary.get_component_bounds(c)
  if abs(o.x-start.x)>e.x+3500 or abs(o.y-start.y)>e.y+3500 or abs(o.z-start.z)>e.z+2200:continue
  mats=[]
  for i in range(c.get_num_materials()):
   m=c.get_material(i);chain=[]
   while m:
    chain.append(m.get_path_name())
    if isinstance(m,u.Material):
     chain.append(dict(blend=str(m.get_editor_property('blend_mode')),attributes=m.get_editor_property('use_material_attributes')));break
    m=m.get_editor_property('parent') if isinstance(m,u.MaterialInstanceConstant) else None
   mats.append(chain)
  rows.append(dict(actor=a.get_actor_label(),path=c.get_path_name(),mesh=c.static_mesh.get_path_name(),min=[o.x-e.x,o.y-e.y,o.z-e.z],max=[o.x+e.x,o.y+e.y,o.z+e.z],materials=mats))
(out/'inventory.json').write_text(json.dumps(dict(start=str(start),components=rows),indent=2),encoding='utf8')
