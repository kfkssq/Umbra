"""Second incremental variant: original full travel sequences, unchanged official transition timing."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueOfficialBaseline';r={}
try:
 E=u.EditorAssetLibrary;base='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
 path='/Game/Characters/Rogue/Review/ABP_SparrowFullTravel'
 assert not E.does_asset_exist(path),'Variant already exists'
 bp=E.duplicate_asset('/Game/Characters/Rogue/Review/ABP_SparrowLowIdle',path);assert bp
 assert u.UmbraRogueLocomotionLibrary.prepare_official_baseline(bp,None,u.load_asset(base+'Sprint_Fwd_Start'),u.load_asset(base+'Sprint_Fwd_Stop'),u.load_asset('/Game/Characters/Rogue/Animation/BS_BowDownLean'))
 assert E.save_loaded_asset(bp,False)
 (out/'FullTravel.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 r.update(status='configured_review_only',path=path,retimed_or_cropped=False,changed_transitions=False)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'full_travel_configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.SystemLibrary.quit_editor()
