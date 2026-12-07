"""Restore only this trial's player fields through UE; preserve other edits and retain review assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueMotionRepair_2026-12-03'
application=json.loads((out/'application.json').read_text(encoding='utf8'))
assert application['status']=='applied_pending_formal_regression','No recorded application to roll back'
before=application['before'];bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(bp.generated_class())
assert c.mesh.anim_class.get_path_name()==application['after']['anim_class'],'Animation changed again; inspect before rollback'
assert c.mesh.get_skeletal_mesh_asset().get_path_name()==application['after']['mesh'],'Mesh changed again; inspect before rollback'
c.mesh.set_skeletal_mesh_asset(u.load_asset(before['mesh']))
c.mesh.set_anim_instance_class(u.load_asset(before['anim_class'].split('.')[0]).generated_class())
for key in ['cloth_velocity_scale','cloth_max_distance_scale']:c.mesh.set_editor_property(key,float(before['component'][key]))
for key in ['max_acceleration','ground_friction','braking_friction','braking_friction_factor','braking_deceleration_walking']:c.character_movement.set_editor_property(key,float(before['movement'][key]))
c.character_movement.set_editor_property('use_separate_braking_friction',before['movement']['use_separate_braking_friction']=='True')
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'rollback.json').write_text(json.dumps({'status':'restored_this_batch_fields_only'},indent=2));u.SystemLibrary.quit_editor()
