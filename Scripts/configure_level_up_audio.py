"""Import the approved L1 sound and configure the central LevelUp event."""
import unreal as u
from pathlib import Path
import hashlib, json, shutil

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/LevelUpAudio'
out.mkdir(parents=True, exist_ok=True)
source = root / 'SourceAssets/BastianhalloLevelUp/LevelUp-hq.ogg'
dest = '/Game/Asset/DownloadedAudio/Freesound/Bastianhallo'
name = 'SW_LevelUp'
task = u.AssetImportTask()
task.set_editor_properties(dict(filename=str(source), destination_path=dest,
    destination_name=name, automated=True, replace_existing=False, save=True))
sound = u.load_asset(dest+'/'+name) if u.EditorAssetLibrary.does_asset_exist(dest+'/'+name) else None
if not sound:
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = u.load_asset(dest+'/'+name)
assert sound and 5.4 < sound.duration < 5.7
sound.set_editor_properties(dict(looping=False, loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
library_path = '/Game/Asset/Audio/Libraries/DA_Audio_Default'
backup = out / 'DA_Audio_Default.before.uasset'
if not backup.exists():
    shutil.copy2(root/'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset', backup)
library = u.load_asset(library_path)
rows = [r for r in library.events if r.event != u.UmbraAudioEvent.LEVEL_UP]
entry = u.UmbraAudioEntry()
entry.set_editor_properties(dict(event=u.UmbraAudioEvent.LEVEL_UP,
    category=u.UmbraAudioCategory.CHARACTER, sounds=[sound], spatial=False,
    volume=.7, pitch_min=1., pitch_max=1., cooldown=.1, global_cooldown=0.))
rows.append(entry)
library.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(library, False)
report = dict(author='Bastianhallo', title='Level up', selection='L1',
    source_url='https://freesound.org/people/Bastianhallo/sounds/682633/',
    download_url='https://cdn.freesound.org/previews/682/682633_8342190-hq.ogg',
    source_type='Public HQ OGG preview; original download was not available locally',
    license='CC0 1.0', license_url='https://creativecommons.org/publicdomain/zero/1.0/',
    attribution_required=False, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    asset=sound.get_path_name(), duration=sound.duration,
    processing='No trimming or pitch changes; imported by Unreal Editor',
    volume=.7, pitch=1., library=library_path, event='LevelUp',
    vfx_status='User supplied Vefects Level Up VFX; imported and configured gold')
(root/'Docs/LevelUpAudioSource.json').write_text(json.dumps(report, indent=2), encoding='utf8')
(out/'import.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('LEVEL_UP_AUDIO_CONFIGURED')

