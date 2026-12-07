"""New-map-only cutaway authoring and collision diagnostics."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatShowcase')
all_actors=list(actors.get_all_level_actors());report={'blocking_candidates':[],'tagged':0}
for a in all_actors:
    o,e=a.get_actor_bounds(False)
    if a.get_actor_enable_collision() and abs(o.x-700)<e.x+100 and abs(o.y)<e.y+100 and o.z-e.z<180 and o.z+e.z>30:
        report['blocking_candidates'].append(dict(name=a.get_name(),label=a.get_actor_label(),origin=str(o),extent=str(e)))
    if not isinstance(a,u.StaticMeshActor):continue
    m=a.static_mesh_component.static_mesh
    if not m:continue
    # Opt in complete structural meshes, not lights, characters, floors or loose props.
    if any(s in m.get_name() for s in ['Wall','Column','Door_Close']) or a.get_actor_label() in ['MasonryBacking','PassageBacking']:
        tags=list(a.tags)
        if 'DungeonCutaway' not in [str(t) for t in tags]:tags.append('DungeonCutaway')
        a.set_editor_property('tags',tags)
        a.static_mesh_component.set_editor_property('cast_hidden_shadow',True)
        report['tagged']+=1
if not any(isinstance(a,u.UmbraDungeonCutaway) for a in all_actors):
    a=actors.spawn_actor_from_class(u.UmbraDungeonCutaway,u.Vector());a.set_actor_label('Showcase_CameraCutaway');a.set_folder_path('Showcase/Runtime')
assert level.save_current_level()
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedShowcase/refine.json').write_text(json.dumps(report,indent=2))
u.SystemLibrary.quit_editor()
