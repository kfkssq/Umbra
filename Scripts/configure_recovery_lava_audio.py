"""Import selected A8/B1 and bind audio to the existing Niagara activation (no PIE/tests)."""
import unreal as u
import array, datetime, hashlib, json, math, shutil, wave
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/RecoveryLavaAudio'
out.mkdir(parents=True, exist_ok=True)
d = u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
bp = u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy')
assert d and bp and d.strike_visual_class == bp.generated_class()
graph = u.UmbraSkillEditorLibrary.describe_template_behavior(bp)
assert 'Duration 1.500000' in graph and 'PS_Impact_ExplosionHeavy_LavaPuddle' in graph
(out / 'visual_graph.txt').write_text(graph, encoding='utf8')
backup = out / ('Backup_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
backup.mkdir()
shutil.copy2(root / 'Content/Skills/Greystone/DA_StoneRecovery.uasset', backup / 'DA_StoneRecovery.uasset')
preserve = ['cast_sound','fall_sound','strike_sound','resolve_voice','recovery_landing_voice','recovery_launch_sound','recovery_descent_whoosh','recovery_descent_arrival_sound']
before = {p:str(d.get_editor_property(p)) for p in preserve}

def import_sound(file, folder, name, loop=False):
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(file), destination_path=folder, destination_name=name, automated=True, replace_existing=True, save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = u.load_asset(folder + '/' + name)
    assert sound
    sound.set_editor_properties(dict(looping=loop, loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE))
    if loop:
        sound.set_editor_property('virtualization_mode', u.VirtualizationMode.PLAY_WHEN_SILENT)
    assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
    return sound

sources = [
    ('mixkit-bubbling-volcano-lava-flow-2444.wav', '/Game/Asset/DownloadedAudio/MixkitLava', 'SW_BubblingVolcanoLavaFlow', 'https://mixkit.co/free-sound-effects/volcano/', 'Mixkit Sound Effects Free License; https://mixkit.co/license/#sfxFree'),
    ('sfxmint-volcano-02.wav', '/Game/Asset/DownloadedAudio/SFXMintVolcano', 'SW_Volcano02', 'https://sfxmint.com/sounds/volcano-02', 'CC0 1.0; AI-generated')
]
report = dict(sources=[], preserved=before, trigger='PS_Impact_ExplosionHeavy_LavaPuddle.OnComponentActivated', visual_delay=1.5, visual_lifetime=d.strike_visual_lifetime, fade_out=.35)
pcm = []
for filename, folder, name, url, license_text in sources:
    source = Path.home() / 'Downloads' / filename
    sound = import_sound(source, folder, name)
    exported = out / (name + '.wav')
    task = u.AssetExportTask()
    task.set_editor_properties(dict(object=sound, exporter=u.SoundExporterWAV(), filename=str(exported), automated=True, prompt=False, replace_identical=True))
    assert u.Exporter.run_asset_export_task(task)
    with wave.open(str(exported), 'rb') as w:
        assert w.getsampwidth() == 2
        pcm.append((w.getframerate(), w.getnchannels(), array.array('h', w.readframes(w.getnframes()))))
    report['sources'].append(dict(file=filename, asset=sound.get_path_name(), duration=sound.duration, source=url, license=license_text, sha256=hashlib.sha256(source.read_bytes()).hexdigest()))

def save_pcm(name, rate, channels, samples, loop):
    file = out / (name + '.wav')
    with wave.open(str(file), 'wb') as w:
        w.setparams((channels, 2, rate, 0, 'NONE', 'not compressed'))
        w.writeframes(samples.tobytes())
    return import_sound(file, '/Game/Skills/Greystone/Audio/Recovery', name, loop)

# Six-second stable middle section, 100ms wrap crossfade; no hard jump on repeat.
rate, channels, samples = pcm[0]
part = samples[round(1 * rate) * channels:round(7.1 * rate) * channels]
cross = round(.1 * rate)
loop = array.array('h', part[cross * channels:-cross * channels])
for i in range(cross):
    t = i / max(1, cross - 1)
    for c in range(channels):
        loop.append(round(part[len(part) - cross * channels + i * channels + c] * (1-t) + part[i * channels + c] * t))
loop_sound = save_pcm('SW_Recovery_LavaLoop', rate, channels, loop, True)

# Remove only leading low-level pre-roll so the blast starts at Niagara activation.
rate, channels, samples = pcm[1]
block = max(1, round(.01 * rate)) * channels
rms = [math.sqrt(sum(v*v for v in samples[i:i+block]) / len(samples[i:i+block])) for i in range(0, len(samples), block)]
first = next(i for i, value in enumerate(rms) if value >= max(rms) * .15)
start = max(0, first * block - round(.003 * rate) * channels)
burst = array.array('h', samples[start:])
frames = len(burst) // channels
for i in range(frames):
    gain = min(1., i / max(1, round(.002*rate)), (frames - 1 - i) / max(1, round(.03*rate)))
    for c in range(channels):
        burst[i*channels+c] = round(burst[i*channels+c] * gain)
burst_sound = save_pcm('SW_Recovery_LavaEruption', rate, channels, burst, False)
d.set_editor_properties(dict(recovery_lava_loop_sound=loop_sound, recovery_eruption_sound=burst_sound,
    recovery_lava_audio_component_name='PS_Impact_ExplosionHeavy_LavaPuddle', recovery_lava_loop_volume=.65,
    recovery_eruption_volume=1., recovery_lava_fade_out=.35))
assert before == {p:str(d.get_editor_property(p)) for p in preserve}
assert u.EditorAssetLibrary.save_loaded_asset(d, False)
report.update(loop_asset=loop_sound.get_path_name(), loop_duration=loop_sound.duration,
    eruption_asset=burst_sound.get_path_name(), eruption_duration=burst_sound.duration, eruption_trim_seconds=start/channels/rate)
(out/'configuration.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('RECOVERY_LAVA_AUDIO_CONFIGURED ' + json.dumps(report, ensure_ascii=False))
