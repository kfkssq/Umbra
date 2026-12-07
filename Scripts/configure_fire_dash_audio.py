"""UE 5.8: a single restrained ignition at the existing dash-start action cue."""
import array
import datetime
import hashlib
import json
import shutil
import wave
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/FireDashAudio'
out.mkdir(parents=True, exist_ok=True)
base = '/Game/Skills/Survival/Audio/SW_FireDash_Ignite'
players = ['/Game/Blueprints/Player/BP_UmbraPlayerState',
           '/Game/Characters/Rogue/BP_SparrowPlayerState']
verify = '-VerifyFireDashAudio' in u.SystemLibrary.get_command_line()
report = {'mode': 'verify' if verify else 'configure', 'players': {}}

if not verify:
    backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    for path in [base] + players:
        src = root / 'Content' / (path.removeprefix('/Game/') + '.uasset')
        if src.exists():
            dst = backup / src.relative_to(root / 'Content')
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    source = u.load_asset('/Game/Skills/Greystone/Audio/SW_OrbitSword_FireImpact')
    assert source
    decoded = out / 'source.wav'
    task = u.AssetExportTask()
    task.set_editor_properties(dict(object=source, exporter=u.SoundExporterWAV(),
        filename=str(decoded), automated=True, prompt=False, replace_identical=True))
    assert u.Exporter.run_asset_export_task(task)
    with wave.open(str(decoded), 'rb') as w:
        rate, channels = w.getframerate(), w.getnchannels()
        assert w.getsampwidth() == 2
        raw = array.array('h', w.readframes(int(.32 * rate)))
    samples = [sum(raw[i:i+channels]) / channels for i in range(0, len(raw), channels)]
    # Keep the ignition attack, remove the long impact tail, and avoid cut clicks.
    samples = [int(x * min(1., i / (.008 * rate), (len(samples)-1-i) / (.10 * rate)))
               for i, x in enumerate(samples)]
    filename = root / 'Content/Skills/Survival/SourceAudio/SW_FireDash_Ignite.wav'
    filename.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(filename), 'wb') as w:
        w.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        w.writeframes(array.array('h', samples).tobytes())
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(filename), destination_path=base.rsplit('/', 1)[0],
        destination_name=base.rsplit('/', 1)[1], automated=True, replace_existing=True, save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = u.load_asset(base)
    assert sound
    sound.set_editor_properties(dict(looping=False, volume=.32,
        loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
    assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
    report['wav_sha256'] = hashlib.sha256(filename.read_bytes()).hexdigest()

sound = u.load_asset(base)
assert sound and not sound.get_editor_property('looping')
assert abs(sound.duration - .32) < .002
assert abs(sound.get_editor_property('volume') - .32) < .001
for path in players:
    bp = u.load_asset(path)
    assert bp, path
    survival = u.get_default_object(bp.generated_class()).survival_component
    if not verify:
        survival.set_editor_property('fire_dash_sound', sound)
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    survival = u.get_default_object(bp.generated_class()).survival_component
    assert survival.get_editor_property('fire_dash_sound') == sound
    report['players'][path] = sound.get_path_name()
report.update(duration=sound.duration, volume=sound.get_editor_property('volume'), looping=False)
(out / ('verify.json' if verify else 'configuration.json')).write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('FIRE_DASH_AUDIO_PASSED ' + report['mode'])
