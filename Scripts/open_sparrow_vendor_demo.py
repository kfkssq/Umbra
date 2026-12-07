"""Open and frame the vendor's original Sparrow instance without saving assets."""
import unreal as u
import json
from pathlib import Path

u.EditorPythonScripting.set_keep_python_script_alive(True)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
rows = []
candidates = []
for actor in actors.get_all_level_actors():
    for mesh in actor.get_components_by_class(u.SkeletalMeshComponent):
        asset = mesh.get_skeletal_mesh_asset()
        if not asset: continue
        rows.append({'actor': actor.get_actor_label(), 'path': actor.get_path_name(),
                     'mesh': asset.get_path_name(), 'animation_mode': str(mesh.animation_mode),
                     'animation_data': str(mesh.animation_data), 'anim_class': str(mesh.anim_class)})
        if asset.get_name() == 'Sparrow': candidates.append(actor)
if candidates:
    actor = candidates[0]
    actors.set_selected_level_actors([actor])
    origin = actor.get_actor_location()
    position = origin + u.Vector(300, -250, 170)
    editor.set_level_viewport_camera_info(position, u.MathLibrary.find_look_at_rotation(position, origin + u.Vector(0, 0, 95)))
out = Path(u.Paths.project_saved_dir()).resolve() / 'PreviewBaseline'
out.mkdir(exist_ok=True)
(out / 'vendor-demo.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
u.log('SPARROW_VENDOR_DEMO_READY: original map, no assets saved')
