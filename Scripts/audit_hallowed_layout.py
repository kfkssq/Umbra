"""Read-only source scene survey. No source packages are saved."""
import unreal as u
import json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedGameplay'
out.mkdir(exist_ok=True)
report={}
def vec(v):return [v.x,v.y,v.z]
try:
    level=u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert level.load_level('/Game/Asset/HallowedDepths/Levels/LVL_HallowedDepths_Main')
    rows=[]
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        origin,extent=a.get_actor_bounds(False)
        row=dict(name=a.get_name(),label=a.get_actor_label(),cls=a.get_class().get_name(),location=vec(a.get_actor_location()),origin=vec(origin),extent=vec(extent),meshes=[])
        for c in a.get_components_by_class(u.StaticMeshComponent):
            row['meshes'].append(dict(name=c.get_name(),mesh=c.static_mesh.get_path_name() if c.static_mesh else '',collision=str(c.get_collision_enabled())))
        rows.append(row)
    report['actors']=rows
    report['api']={n:str(getattr(u.EditorActorSubsystem,n).__doc__) for n in ['duplicate_actor','duplicate_actors']}
    report['cube_builder_exposed']=hasattr(u,'CubeBuilder')
    report['result']='passed'
except Exception:report.update(result='failed',error=traceback.format_exc())
(out/'layout.json').write_text(json.dumps(report,indent=2),encoding='utf8')
