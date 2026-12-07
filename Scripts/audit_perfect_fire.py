import unreal as u
from pathlib import Path
system = u.load_asset('/Game/Asset/Vefects/Free_Fire/Shared/Particles/NS_Fire_Small_Simple')
report = u.UmbraBurningPreviewLibrary.review_perfect_fire(system, False)
(Path(u.Paths.project_saved_dir()) / 'EnemyFreeFireReview/parameters.txt').write_text(report, encoding='utf-8')
