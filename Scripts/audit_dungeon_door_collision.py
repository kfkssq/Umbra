import unreal as u,json
from pathlib import Path
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem);rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m or not any(t in m.get_name() for t in ['Gate','Entry','Door','TombWall_01_Wall','TombWall_03_Wall']):continue
  o,e,_=u.SystemLibrary.get_component_bounds(c)
  rows.append(dict(actor=a.get_actor_label(),path=c.get_path_name(),mesh=m.get_path_name(),origin=[o.x,o.y,o.z],extent=[e.x,e.y,e.z],rotation=str(c.get_world_rotation()),simple=S.get_simple_collision_count(m),convex=S.get_convex_collision_count(m),complexity=str(S.get_collision_complexity(m)),step=str(c.get_editor_property('can_character_step_up_on'))))
  if hasattr(u.UmbraDungeonTraversalTestLibrary,'inspect_door_collision') and any(t in m.get_name() for t in ['Entry','Gate_01_01','Gate_01_03']):
   rows[-1]['profile']=u.UmbraDungeonTraversalTestLibrary.inspect_door_collision(c)
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonTraversal'
(out/'doors.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
