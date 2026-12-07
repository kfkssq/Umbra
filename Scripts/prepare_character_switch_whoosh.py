"""Preserve the downloaded original; extract a 300 ms transient without repitching."""
import array
import hashlib
import json
import math
from pathlib import Path
import shutil
import wave

root = Path(__file__).resolve().parents[1]
source = root / 'SourceArt/Audio/SFXMint/transition-whoosh-87.wav'
source.parent.mkdir(parents=True, exist_ok=True)
if not source.exists():
    shutil.copy2(Path.home() / 'Downloads/sfxmint-transition-whoosh-87.wav', source)
with wave.open(str(source), 'rb') as w:
    params = w.getparams()
    assert params.sampwidth == 2 and params.nchannels == 2
    samples = array.array('h', w.readframes(params.nframes))
rate, channels = params.framerate, params.nchannels
frames = round(rate * .3)
# Find the strongest 10 ms transient, retaining 30 ms of its approach.
hop = round(rate * .01)
energies = [sum(x*x for x in samples[i*channels:(i+hop)*channels])
            for i in range(0, params.nframes-hop, hop)]
peak = max(range(len(energies)), key=energies.__getitem__) * hop
start = max(0, min(peak-round(rate*.03), params.nframes-frames))
clip = samples[start*channels:(start+frames)*channels]
for frame in range(frames):
    fade_in = min(1., frame/(rate*.005))
    fade_out = min(1., (frames-1-frame)/(rate*.065))
    gain = fade_in * math.sin(fade_out*math.pi/2)**2
    for channel in range(channels):
        index = frame*channels+channel
        clip[index] = round(clip[index]*gain)
dest = root / 'SourceArt/Audio/CharacterSwitch/CharacterSwitch_MagicShort.wav'
dest.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(dest), 'wb') as w:
    w.setparams(params)
    w.writeframes(clip.tobytes())
manifest_path = root / 'Docs/CharacterSwitchAudioSource.json'
previous = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
if previous.get('author') == 'Kenney':
    (root/'Docs/CharacterSwitchAudioSource_Kenney.json').write_text(json.dumps(previous, indent=2), encoding='utf8')
manifest = dict(author='SFXMint', source_page='https://sfxmint.com/sounds/transition-whoosh-87',
    license='CC0 1.0 (publisher stated)', attribution_required=False, origin='AI-generated (publisher stated)',
    download_date='2026-11-30', original_file=source.name,
    original_sha256=hashlib.sha256(source.read_bytes()).hexdigest().upper(),
    source_copy=source.relative_to(root).as_posix(),
    original_asset_path='/Game/Asset/DownloadedAudio/SFXMint/SW_TransitionWhoosh87',
    import_source=dest.relative_to(root).as_posix(),
    derived_sha256=hashlib.sha256(dest.read_bytes()).hexdigest().upper(),
    asset_path='/Game/UI/Party/Audio/SW_CharacterSwitchMagicShort',
    processing=dict(start_seconds=start/rate, duration_seconds=.3, fade_in_seconds=.005,
                    fade_out_seconds=.065, pitch=1., volume=.65, normalization=False),
    previous_source='Docs/CharacterSwitchAudioSource_Kenney.json')
# This rejected candidate must not overwrite the user's active original selection.
(root/'Saved/CharacterSwitchAudio/short-candidate-source.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
print(json.dumps(manifest, indent=2))
