"""Import approved mix and source recordings; append only the reaction's audio row."""
import unreal as u, json, hashlib, sys
from pathlib import Path
root = Path(u.Paths.project_dir()).resolve()
sys.path.insert(0, str(root/'Saved/AudioTools'))
import soundfile as sf
meta_path = root/'Docs/PoisonFireAudioPreview.json'
meta = json.loads(meta_path.read_text(encoding='utf-8'))
assets = []
for source in meta['sources']:
    original = Path(source['file'])
    assert hashlib.sha256(original.read_bytes()).hexdigest() == source['sha256']
    data, rate = sf.read(str(original), always_2d=True)
    wav = original.with_suffix('.wav')
    sf.write(str(wav), data, rate, subtype='PCM_16')
    author = 'freesound_community' if source['id'] == 'explosion' else 'biww'
    name = 'SW_MediumExplosion40472' if source['id'] == 'explosion' else 'SW_BigFireBlast561961'
    dest = '/Game/Asset/DownloadedAudio/Pixabay/' + author
    source['asset_path'] = dest + '/' + name
    source['import_wav_sha256'] = hashlib.sha256(wav.read_bytes()).hexdigest()
    source['import_conversion'] = 'Decode full MP3 to PCM16 WAV at native rate, stereo; no trim or gain.'
    assets.append((wav, dest, name))
mix = Path(meta['mixes'][0]['file'])
assert hashlib.sha256(mix.read_bytes()).hexdigest() == meta['mixes'][0]['sha256']
assets.append((mix, '/Game/Combat/Elements/Audio', 'SW_PoisonFireBalanced'))
for file, dest, name in assets:
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(file), destination_path=dest, destination_name=name,
        automated=True, replace_existing=True, save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = u.load_asset(dest + '/' + name)
    assert isinstance(sound, u.SoundWave)
    sound.set_editor_property('looping', False)
    assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
lib = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows = [e for e in lib.get_editor_property('events') if e.event != u.UmbraAudioEvent.POISON_FIRE_EXPLOSION]
entry = u.UmbraAudioEntry()
entry.set_editor_properties(dict(event=u.UmbraAudioEvent.POISON_FIRE_EXPLOSION,
    category=u.UmbraAudioCategory.COMBAT, sounds=[u.load_asset('/Game/Combat/Elements/Audio/SW_PoisonFireBalanced')],
    spatial=True, volume=1., pitch_min=1., pitch_max=1., probability=1., cooldown=.05, global_cooldown=0.,
    attenuation=u.load_asset('/Game/Skills/Greystone/Audio/Damage/ATT_DamageImpact')))
rows.append(entry)
lib.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(lib, False)
meta.update(status='imported_bound_center_reaction', selected_asset='/Game/Combat/Elements/Audio/SW_PoisonFireBalanced')
meta['validation'].update(unreal_import='passed', gameplay_binding='PoisonFireExplosion central library event; pending PIE')
meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
u.SystemLibrary.quit_editor()
