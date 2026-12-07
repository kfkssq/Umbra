"""Explicit poison-volume tuning; edits/saves only the approved Niagara system."""
import unreal as u
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve() / 'PoisonStatus/AccumulationFix'
out.mkdir(parents=True, exist_ok=True)
report = u.UmbraSkillEditorLibrary.tune_poison_status_volume()
(out / 'tuning.txt').write_text(report, encoding='utf-8')
assert 'Valid=1 Ready=1' in report, report
assert u.EditorAssetLibrary.save_loaded_asset(u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison'), False)
u.log('POISON_VOLUME_TUNED')
