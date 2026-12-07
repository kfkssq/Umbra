"""Import one CC0 source and configure committed-switch presentation in UE."""
import unreal as u, json, hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
manifest=json.loads((root/'Docs/CharacterSwitchAudioSource.json').read_text(encoding='utf-8-sig'))
source=root/manifest['source_copy']
assert hashlib.sha256(source.read_bytes()).hexdigest().upper()==manifest['original_sha256']
if 'original_asset_path' in manifest:
    original_path=manifest['original_asset_path']
    if not u.load_asset(original_path):
        original_task=u.AssetImportTask()
        original_task.set_editor_properties(dict(filename=str(source),destination_path=original_path.rsplit('/',1)[0],destination_name=original_path.rsplit('/',1)[1],automated=True,replace_existing=False,save=True))
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([original_task])
    assert isinstance(u.load_asset(original_path),u.SoundWave)
source=root/manifest.get('import_source',manifest['source_copy'])
assert hashlib.sha256(source.read_bytes()).hexdigest().upper()==manifest.get('derived_sha256',manifest['original_sha256'])
path=manifest['asset_path']
sound=u.load_asset(path)
if not sound:
    task=u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(source),destination_path=path.rsplit('/',1)[0],destination_name=path.rsplit('/',1)[1],automated=True,replace_existing=False,save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound=u.load_asset(path)
assert isinstance(sound,u.SoundWave)
library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
entries=[e for e in library.events if e.event!=u.UmbraAudioEvent.CHARACTER_SWITCH]
entry=u.UmbraAudioEntry()
entry.set_editor_properties(dict(event=u.UmbraAudioEvent.CHARACTER_SWITCH,category=u.UmbraAudioCategory.UI,sounds=[sound],spatial=False,volume=.65,pitch_min=1.,pitch_max=1.,probability=1.,cooldown=.08,global_cooldown=0.))
entries.append(entry);library.set_editor_property('events',entries)
assert u.EditorAssetLibrary.save_loaded_asset(library,False)
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerController')
defaults=u.get_default_object(bp.generated_class())
fx=u.load_asset('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_Psionic')
assert isinstance(fx,u.NiagaraSystem)
defaults.set_editor_properties(dict(character_switch_effect=fx,character_switch_effect_scale=.65))
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
out=root/'Saved/CharacterSwitchAudio';out.mkdir(exist_ok=True)
(out/'installed.json').write_text(json.dumps(dict(result='passed',sound=path,duration=sound.duration,effect=fx.get_path_name(),volume=.65,pitch=1.,scale=.65),indent=2),encoding='utf8')
# Export after saving: the exporter may create transient SoundWave objects.
task=u.AssetExportTask();task.set_editor_properties(dict(object=sound,filename=str(out/'character_switch_current.wav'),automated=True,prompt=False,replace_identical=True,exporter=u.SoundExporterWAV()))
assert u.Exporter.run_asset_export_task(task)
u.SystemLibrary.quit_editor()
