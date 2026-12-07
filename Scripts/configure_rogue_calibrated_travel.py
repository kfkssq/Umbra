"""Restore measured loop cadence as an independent, reviewable graph change."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueOfficialBaseline';r={}
try:
 E=u.EditorAssetLibrary;path='/Game/Characters/Rogue/Review/ABP_SparrowCalibratedTravel'
 assert not E.does_asset_exist(path),'Variant already exists'
 bp=E.duplicate_asset('/Game/Characters/Rogue/Review/ABP_SparrowTimedTravel',path);assert bp
 assert u.UmbraRogueLocomotionLibrary.configure_travel_run_rate(bp)
 u.get_default_object(bp.generated_class()).set_editor_property('source_run_speed',775.)
 assert E.save_loaded_asset(bp,False)
 (out/'CalibratedTravel.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 r.update(status='configured_review_only',path=path,source_run_speed=775.,start_stop_unchanged=True)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'rate_configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.SystemLibrary.quit_editor()
