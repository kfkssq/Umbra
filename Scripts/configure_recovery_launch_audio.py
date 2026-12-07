"""Selected Uppbeat flyby, triggered at the end of the recovery pull field."""
import unreal as u, json, hashlib, datetime, shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RecoveryLaunchAudio';out.mkdir(exist_ok=True)
source=Path.home()/'Downloads/superhero-flying-past-gfx-sounds-1-00-02.mp3'
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path='/Game/Asset/DownloadedAudio/GFXSoundsSuperhero',destination_name='SW_SuperheroFlyingPast',automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound=u.load_asset('/Game/Asset/DownloadedAudio/GFXSoundsSuperhero/SW_SuperheroFlyingPast')
sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE))
assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
report=dict(source='https://uppbeat.io/sfx/superhero-flying-past/162602/42035',author='GFX Sounds',license='Uppbeat Basic License (free individual own content)',license_url='https://uppbeat.io/uppbeat-basic-license',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),duration=sound.duration,delay=d.recovery_pull_duration,volume=d.skill_sound_volume,previous_vanish=d.vanish_sound.get_path_name() if d.vanish_sound else None)
d.set_editor_property('recovery_launch_sound',sound)
d.set_editor_property('vanish_sound',None)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('RECOVERY_LAUNCH_CONFIGURED '+json.dumps(report))
