"""Review-only large explosion at enemy capsule center, double explosion size."""
import runpy
from pathlib import Path
import unreal

runpy.run_path(str(Path(unreal.Paths.project_dir()).resolve() / 'Scripts/preview_poison_fire_candidates.py'), init_globals={
    'REVIEW_OUTPUT': 'Saved/LargeExplosionCenterReview',
    'REVIEW_CANDIDATES': [('Large_Center_2x', '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Large_001_01')],
    'REVIEW_SHOT_TIME': .6,
    'REVIEW_ENEMY_CENTER': True,
    'REVIEW_FLOAT_PARAMETERS': {'User.EXP_Size': 800.0},
})
