"""Save presentation spacing only, then run the real-hit PIE smoke."""
import unreal as u,runpy
from pathlib import Path
bp=u.load_asset('/Game/UI/Combat/WBP_DamageNumber')
cdo=u.get_default_object(bp.generated_class());cdo.set_editor_property('component_spacing',96.)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
runpy.run_path(str(Path(u.Paths.project_dir())/'Scripts/smoke_damage_number_parts.py'),run_name='__main__')
