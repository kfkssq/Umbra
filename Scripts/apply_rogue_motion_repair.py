"""Apply only after combined evidence and continuous visual review. Never run while another editor owns unsaved work."""
import unreal as u,json,hashlib,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueMotionRepair_2026-12-03';E=u.EditorAssetLibrary;r={'status':'not_applied'}
try:
 audit=json.loads((out/'audit.json').read_text(encoding='utf8'))
 checks=json.loads((out/'candidate_validation.json').read_text(encoding='utf8'))
 review=json.loads((out/'visual_review.json').read_text(encoding='utf8'))
 assert checks['ready_for_visual_review'],'Behavior evidence is not ready'
 assert review.get('status')=='reviewed' and review.get('suitable_for_application') is True,'Continuous visual review still required'
 path='Content/Characters/Rogue/BP_Sparrow.uasset'
 assert hashlib.sha256((root/path).read_bytes()).hexdigest()==audit['hashes'][path],'Player changed since baseline: inspect and merge, never overwrite blindly'
 bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(bp.generated_class())
 assert c.mesh.anim_class.get_path_name()==audit['anim_class']
 assert c.mesh.get_skeletal_mesh_asset().get_path_name()==audit['mesh']
 candidate=u.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowMotionRepair')
 mesh=u.load_asset('/Game/Characters/Rogue/Meshes/SK_SparrowRogueMotion_R2');assert candidate and mesh
 c.mesh.set_skeletal_mesh_asset(mesh);c.mesh.set_anim_instance_class(candidate.generated_class())
 c.mesh.set_editor_properties(dict(cloth_velocity_scale=1.,cloth_max_distance_scale=1.))
 c.character_movement.set_editor_properties(dict(max_acceleration=1800.,ground_friction=8.,use_separate_braking_friction=True,braking_friction=0.,braking_friction_factor=1.,braking_deceleration_walking=2000.))
 u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
 r.update(status='applied_pending_formal_regression',before=audit,after={'anim_class':c.mesh.anim_class.get_path_name(),'mesh':c.mesh.get_skeletal_mesh_asset().get_path_name()})
except Exception:r.update(status='not_applied',error=traceback.format_exc());u.log_error(r['error'])
(out/'application.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.SystemLibrary.quit_editor()
