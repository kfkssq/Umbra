"""Review-only slow gait; keep production movement, animation and decals untouched."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;report=[]
for kind in ['DarkKnight','Skeleton']:
    path='/Game/Enemies/'+kind+'/Review/Pull/ABP_PullSluggish'
    bp=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Enemies/'+kind+'/Animation/ABP_'+kind,path)
    assert bp and u.UmbraEnemyRecoveryEditorLibrary.configure_pull_review_blend_times(bp,.2,.25)
    cdo=u.get_default_object(bp.generated_class())
    cdo.set_editor_properties(dict(pull_play_rate_scale=.65,pull_max_play_rate=1.25))
    assert E.save_loaded_asset(bp,False)
    report.append(dict(asset=path,scale=cdo.get_editor_property('pull_play_rate_scale'),cap=cdo.get_editor_property('pull_max_play_rate'),enter=.2,exit=.25))
Path(u.Paths.project_saved_dir(),'RecoveryPullReview/sluggish-assets.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('SLUGGISH_PULL_REVIEW_READY')
