"""Create only project-owned review copies; preserve vendor assets."""
import unreal as u
from pathlib import Path
source = '/Game/Asset/Vefects/Free_Fire/Shared/Particles/NS_Fire_Small_Simple'
for suffix in ['Torso', 'Limb']:
    target = '/Game/Combat/Elements/NS_PerfectFire_' + suffix + '_Preview'
    asset = u.load_asset(target) if u.EditorAssetLibrary.does_asset_exist(target) else u.EditorAssetLibrary.duplicate_asset(source, target)
    assert asset
    report = u.UmbraBurningPreviewLibrary.review_perfect_fire(asset, True)
    assert 'enabled=0' in report and 'Uniform Sprite Size Max' in report, report
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
    (Path(u.Paths.project_saved_dir()) / ('EnemyFreeFireReview/tuned_' + suffix + '.txt')).write_text(report, encoding='utf-8')
