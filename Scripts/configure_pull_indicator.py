"""Bind the user-approved decal without reapplying skill or enemy tuning."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
path='/Game/Skills/Greystone/Presentation/M_PullIndicator'
material=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/Greystone/Review/Pull/M_PullRingReview',path)
assert material and E.save_loaded_asset(material,False)
report=[]
for kind,prefix in [('DarkKnight','Knight'),('Skeleton','Skeleton')]:
    for suffix in ['Normal','Elite']:
        bp=u.load_asset('/Game/Enemies/'+kind+'/BP_'+prefix+suffix);assert bp
        control=u.get_default_object(bp.generated_class()).get_component_by_class(u.UmbraEnemyControlComponent)
        control.set_editor_properties(dict(pull_indicator_material=material,pull_indicator_radius=45.,pull_indicator_fade_duration=.2))
        u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
        report.append(bp.get_path_name())
Path(u.Paths.project_saved_dir(),'RecoveryPullReview/indicator-config.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('PULL_INDICATOR_CONFIGURED')
