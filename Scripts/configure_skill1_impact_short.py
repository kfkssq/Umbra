"""UE-only: remove the confirmed whoosh tail from skill 1's explosion, preserving its source."""
import datetime
import hashlib
import json
import shutil
import struct
import wave
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/Skill1Tail'
out.mkdir(parents=True, exist_ok=True)
source_path = '/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact'
destination = '/Game/Skills/Greystone/Audio/Damage/SW_SwordWave_ImpactShort'
source = u.load_asset(source_path)
assert source
exported = out / 'EpicSpellImpact-source.wav'
task = u.AssetExportTask()
task.set_editor_properties(dict(object=source, filename=str(exported), automated=True,
    prompt=False, replace_identical=True, exporter=u.SoundExporterWAV()))
assert u.Exporter.run_asset_export_task(task)
with wave.open(str(exported), 'rb') as reader:
    channels, width, rate = reader.getnchannels(), reader.getsampwidth(), reader.getframerate()
    raw = reader.readframes(reader.getnframes())
assert width == 2
samples = list(struct.unpack('<' + 'h' * (len(raw) // 2), raw))
frames = round(rate * .55)
fade_frames = round(rate * .18)
assert len(samples) > frames * channels
short = samples[:frames * channels]
for frame in range(frames - fade_frames, frames):
    gain = (frames - 1 - frame) / (fade_frames - 1)
    for channel in range(channels):
        index = frame * channels + channel
        short[index] = round(short[index] * gain)
derived = out / 'SW_SwordWave_ImpactShort.wav'
with wave.open(str(derived), 'wb') as writer:
    writer.setparams((channels, width, rate, 0, 'NONE', 'not compressed'))
    writer.writeframes(struct.pack('<' + 'h' * len(short), *short))

backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for package in [destination, '/Game/Asset/Audio/Libraries/DA_Audio_Default']:
    path = root / 'Content' / (package.removeprefix('/Game/') + '.uasset')
    if path.exists():
        copy = backup / path.relative_to(root / 'Content')
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, copy)
folder, name = destination.rsplit('/', 1)
task = u.AssetImportTask()
task.set_editor_properties(dict(filename=str(derived), destination_path=folder,
    destination_name=name, automated=True, replace_existing=True, save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound = u.load_asset(destination)
assert sound and abs(sound.get_editor_property('duration') - .55) < .001
sound.set_editor_properties(dict(looping=False, loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
definition = u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
rows = list(library.events)
selected = [e for e in rows if e.event == u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id == definition.skill_id]
assert len(selected) == 1
entry = selected[0]
before = [s.get_path_name() for s in entry.sounds]
entry.set_editor_property('sounds', [sound])
library.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(library, False)
assert definition.strike_sound.get_name() == 'swordswing_fast_01'
(out / 'short-impact.json').write_text(json.dumps(dict(source=source_path,
    source_sha256=hashlib.sha256(exported.read_bytes()).hexdigest(), destination=destination,
    original_duration=len(samples) / channels / rate, duration=.55, fade_seconds=.18,
    before=before, volume=entry.volume, backup=str(backup)), indent=2), encoding='utf8')
