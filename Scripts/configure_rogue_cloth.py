"""Tune gameplay Rogue cloth only; preserve vendor cloth assets and portrait studios."""
import unreal as u,json,runpy
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueBowDown'
bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');mesh=u.get_default_object(bp.generated_class()).mesh
before={n:mesh.get_editor_property(n) for n in ['cloth_velocity_scale','cloth_max_distance_scale','teleport_rotation_threshold','reset_after_teleport']}
mesh.set_editor_property('cloth_velocity_scale',.25)
mesh.set_editor_property('cloth_max_distance_scale',.35)
mesh.set_editor_property('teleport_rotation_threshold',60.)
mesh.set_editor_property('reset_after_teleport',True)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
report=out/'cloth_configuration.json'
if report.exists():before=json.loads(report.read_text(encoding='utf8'))['before']
report.write_text(json.dumps({'before':before,'after':{'cloth_velocity_scale':.25,'cloth_max_distance_scale':.35,'teleport_rotation_threshold':60.,'reset_after_teleport':True}},indent=2),encoding='utf8')
runpy.run_path(str(Path(u.Paths.project_dir())/'Scripts/smoke_rogue_bow_down.py'))
