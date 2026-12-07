"""Original large explosion: one temporary PIE still, no asset saves."""
import runpy
from pathlib import Path
import unreal

runpy.run_path(str(Path(unreal.Paths.project_dir()).resolve() / 'Scripts/preview_poison_fire_candidates.py'), init_globals={
    'REVIEW_OUTPUT': 'Saved/LargeExplosionReview',
    'REVIEW_CANDIDATES': [('Large_Original', '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Large_001_01')],
    'REVIEW_SHOT_TIME': .6,
})
