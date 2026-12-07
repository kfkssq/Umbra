"""UE 5.8: preserve original CC0 recording, derive a flight-length mono clip, bind skill 1 only."""
import datetime, hashlib, json, shutil, struct, wave
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/DeepHeavyWhoosh'
source = out / 'Source/877977__qvantor__whoosh-deep-heavy.wav'
data = source.read_bytes()
assert data[:4] == b'RIFF' and data[8:12] == b'WAVE'
chunks = {}; offset = 12
while offset + 8 <= len(data):
    name, size = struct.unpack_from('<4sI', data, offset)
    chunks[name] = data[offset+8:offset+8+size]
    offset += 8 + size + size % 2
fmt = chunks[b'fmt ']
tag, channels, rate, _, align, bits = struct.unpack_from('<HHIIHH', fmt)
assert channels == 2 and rate == 48000 and bits == 24
assert tag == 1 or (tag == 65534 and struct.unpack_from('<I', fmt, 24)[0] == 1)
pcm = chunks[b'data']; assert len(pcm) % align == 0
samples = [sum(int.from_bytes(pcm[i+c*3:i+c*3+3], 'little', signed=True)
               for c in range(channels)) / channels / 8388608 for i in range(0, len(pcm), align)]
assert abs(len(samples)/rate - 3.) < .02
d = u.load_asset('/Game/Skills/Greystone/DA_BreachSlash'); assert d
duration = d.target_line_length / d.projectile_initial_speed
assert .1 < duration < 3
# Select the highest-energy flight-length window without changing pitch (preserve bass).
count = round(duration * rate)
energy = [0.]
for s in samples: energy.append(energy[-1] + s*s)
start = max(range(0, len(samples)-count+1, 480), key=lambda i: energy[i+count]-energy[i])
clip = samples[start:start+count]
fade = min(round(.015*rate), count//4)
for i in range(fade):
    clip[i] *= i/fade
    clip[-1-i] *= i/fade
derived = out / 'SW_SwordWave_DeepHeavy.wav'
with wave.open(str(derived), 'wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'))
    w.writeframes(b''.join(struct.pack('<h', round(max(-1.,min(1.,s))*32767)) for s in clip))
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
backup = out / 'Backup' / stamp
packages = ['/Game/Asset/DownloadedAudio/QvantorWhooshDeepHeavy/SW_WhooshDeepHeavy_Original',
            '/Game/Skills/Greystone/Audio/SW_SwordWave_DeepHeavy',
            '/Game/Skills/Greystone/DA_BreachSlash']
for p in packages:
    src = root / 'Content' / (p.removeprefix('/Game/')+'.uasset')
    if src.exists():
        dst = backup / src.relative_to(root/'Content'); dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
def import_wave(path, package):
    task = u.AssetImportTask()
    dest, name = package.rsplit('/',1)
    task.set_editor_properties(dict(filename=str(path),destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound=u.load_asset(package); assert isinstance(sound,u.SoundWave)
    sound.set_editor_property('looping',False)
    assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
    return sound
original = import_wave(source,packages[0]); assert abs(original.duration-3.)<.02
sound = import_wave(derived,packages[1]); assert abs(sound.duration-duration)<.02
fields=['cast_sound','strike_sound','impact_sound','cast_voice','resolve_voice','skill_sound_volume',
        'projectile_initial_speed','target_line_length','montage','damage','resource_cost','cooldown_seconds']
before={k:str(d.get_editor_property(k)) for k in fields}
previous=str(d.projectile_sound)
d.set_editor_property('projectile_sound',sound)
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
report=dict(author='Qvantor',license='CC0',source_url='https://freesound.org/people/Qvantor/sounds/877977/',
    original_sha256=hashlib.sha256(data).hexdigest(),original_duration=original.duration,
    derived_sha256=hashlib.sha256(derived.read_bytes()).hexdigest(),crop_start=start/rate,
    duration=sound.duration,flight_seconds=duration,fade_seconds=.015,processing='mono average, 16-bit, unchanged pitch and gain',
    previous=previous,sound=sound.get_path_name(),gain=d.skill_sound_volume*.35,backup=str(backup),preserved=before)
(out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('DEEP_HEAVY_WHOOSH_CONFIGURED')
