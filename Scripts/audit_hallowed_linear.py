import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
r=[]
for a in actors.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    if a.get_actor_enable_collision() and o.x-e.x<-3050 and o.x+e.x>-3800 and abs(o.y)<e.y+100 and o.z-e.z<200 and o.z+e.z>30:
        r.append(dict(name=a.get_name(),label=a.get_actor_label(),hidden=a.get_editor_property('hidden'),origin=[o.x,o.y,o.z],extent=[e.x,e.y,e.z],meshes=[c.static_mesh.get_path_name() if c.static_mesh else '' for c in a.get_components_by_class(u.StaticMeshComponent)]))
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear/connection-audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
