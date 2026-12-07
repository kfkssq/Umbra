"""Only changes the start entry/exit; no cropped or retimed animation assets."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueOfficialBaseline';r={}
try:
 E=u.EditorAssetLibrary;path='/Game/Characters/Rogue/Review/ABP_SparrowTimedTravel'
 assert not E.does_asset_exist(path),'Variant already exists'
 bp=E.duplicate_asset('/Game/Characters/Rogue/Review/ABP_SparrowFullTravel',path);assert bp
 assert u.UmbraRogueLocomotionLibrary.configure_travel_start_timing(bp,.60,.25)
 assert E.save_loaded_asset(bp,False)
 (out/'TimedTravel.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 r.update(status='configured_review_only',path=path,start_position=0,exit_source_time=.60,blend_seconds=.25,stop_unchanged=True)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'timing_configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.SystemLibrary.quit_editor()
