"""Advance the selected flyby without changing pull, animation, pitch or audio length."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RecoveryLaunchAudio'
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
previous=d.recovery_launch_audio_lead_time
d.set_editor_property('recovery_launch_audio_lead_time',.25)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'timing-configuration.json').write_text(json.dumps(dict(previous_lead=previous,lead=d.recovery_launch_audio_lead_time,start=d.recovery_pull_duration-d.recovery_launch_audio_lead_time,pull_duration=d.recovery_pull_duration,ascent_vfx=d.recovery_ascend_start_time/d.play_rate,vanish=d.recovery_vanish_time/d.play_rate,hidden_duration=d.recovery_hidden_duration),indent=2),encoding='utf8')
u.log('RECOVERY_LAUNCH_TIMING_SAVED')
