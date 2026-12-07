"""Inspect source assembly transforms and per-instance material overrides without saving."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSamples';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
rows=[]
for a in actors.get_all_level_actors():
    pos=a.get_actor_location();rot=a.get_actor_rotation();scale=a.get_actor_scale3d();o,e=a.get_actor_bounds(False)
    row=dict(name=a.get_name(),label=a.get_actor_label(),cls=a.get_class().get_name(),pos=[pos.x,pos.y,pos.z],rot=[rot.pitch,rot.yaw,rot.roll],scale=[scale.x,scale.y,scale.z],origin=[o.x,o.y,o.z],extent=[e.x,e.y,e.z],hidden=a.get_editor_property('hidden'),components=[])
    for c in a.get_components_by_class(u.StaticMeshComponent):
        if c.static_mesh:row['components'].append(dict(mesh=c.static_mesh.get_path_name(),materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())]))
    rows.append(row)
(out/'assemblies.json').write_text(json.dumps(rows,indent=2),encoding='utf8')

