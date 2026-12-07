import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitFireReview';out.mkdir(exist_ok=True)
rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 cs=[]
 for c in a.get_components_by_class(u.SceneComponent):
  row={'name':c.get_name(),'class':c.get_class().get_name(),'location':str(c.get_world_location())}
  if isinstance(c,u.NiagaraComponent): row['asset']=str(c.get_asset())
  elif isinstance(c,u.StaticMeshComponent):row['asset']=str(c.static_mesh)
  elif isinstance(c,u.SkeletalMeshComponent):row['asset']=str(c.get_editor_property('skeletal_mesh_asset'))
  else:continue
  if isinstance(c,u.MeshComponent):row['materials']=[str(c.get_material(i)) for i in range(c.get_num_materials())]
  cs.append(row)
 if cs:rows.append({'actor':a.get_actor_label(),'path':a.get_path_name(),'location':str(a.get_actor_location()),'components':cs})
(out/'original_scene.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
