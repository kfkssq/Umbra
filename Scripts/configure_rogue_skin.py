"""Apply approved Rogue Sparrow skin only; preserve animation and gameplay tuning."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueParityRepair'
out.mkdir(exist_ok=True)
p='/Game/Characters/Rogue/BP_Sparrow'
bp=u.load_asset(p);assert bp
c=u.get_default_object(bp.generated_class())
mesh=u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue');assert mesh
before=str(c.mesh.get_skeletal_mesh_asset())
c.mesh.set_skeletal_mesh_asset(mesh)
# Material slots differ between vendor skins. Do not retain the base skin's overrides.
c.mesh.set_editor_property('override_materials',[])
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'skin.json').write_text(json.dumps({'before':before,'after':mesh.get_path_name(),'animation_class':str(c.mesh.get_editor_property('anim_class'))},indent=2),encoding='utf8')
