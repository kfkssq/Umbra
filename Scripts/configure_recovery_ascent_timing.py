"""Editor-only timing adjustment; preserve the authored dissolve and vendor Niagara."""
import unreal as u
import datetime,json,shutil
from pathlib import Path

root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/RecoveryAscentTiming'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
assert d and d.recovery_teleport_curves and d.recovery_aim_after_ascent
keys=['recovery_ascend_start_time','recovery_vanish_time','recovery_hidden_duration','play_rate']
before={k:d.get_editor_property(k) for k in keys}
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
# Animation seconds: advance the whole authored red-ember sequence, including its late rise.
# Keep the dissolve intact; only remove the idle gap before target selection (game seconds).
d.set_editor_properties(dict(recovery_ascend_start_time=1.0,recovery_hidden_duration=.1))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
after={k:d.get_editor_property(k) for k in keys}
(out/'configuration.json').write_text(json.dumps(dict(before=before,after=after,
    aim_seconds=d.recovery_vanish_time/d.play_rate+d.recovery_hidden_duration),indent=2),encoding='utf-8')
u.log('RECOVERY_ASCENT_TIMING_SAVED')
