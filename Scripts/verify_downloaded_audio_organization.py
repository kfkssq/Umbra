"""Independent UE reload: check references, redirectors and unchanged exported audio."""
import hashlib
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/DownloadedAudioOrganization'
out.mkdir(parents=True, exist_ok=True)
manifest = json.loads((root / 'Docs/DownloadedAudioOrganization.json').read_text(encoding='utf8'))
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
new_assets = registry.get_assets_by_path('/Game/Asset/DownloadedAudio', recursive=True, include_only_on_disk_assets=True)
assert len(new_assets) == 18, [(str(a.package_name),str(a.asset_name)) for a in new_assets]
assert all(str(a.asset_class_path.asset_name) == 'SoundWave' for a in new_assets)
options = u.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)
results = []
old_paths = {a['old'] for a in manifest['assets']}
for row in manifest['assets']:
    old_dir = row['old'].rsplit('/', 1)[0]
    assert not registry.get_assets_by_path(old_dir, recursive=True), old_dir
    assert not registry.get_referencers(row['old'], options), row['old']
    sound = u.load_asset(row['new'])
    assert isinstance(sound, u.SoundWave), row['new']
    assert abs(sound.get_editor_property('duration') - row['duration']) < .00001
    exported = out / ('after-' + sound.get_name() + '.wav')
    task = u.AssetExportTask()
    task.set_editor_properties(dict(object=sound, filename=str(exported), automated=True, prompt=False,
        replace_identical=True, exporter=u.SoundExporterWAV()))
    assert u.Exporter.run_asset_export_task(task)
    assert hashlib.sha256(exported.read_bytes()).hexdigest() == row['pcm_sha256'], row['new']
    for ref in row['referencers']:
        assert u.load_asset(ref), ref
        deps = {str(p) for p in registry.get_dependencies(ref, options)}
        assert row['new'] in deps and not deps.intersection(old_paths), (ref, deps)
    results.append(dict(package=row['new'], unchanged_audio=True, references_checked=row['referencers']))
(out / 'validation.json').write_text(json.dumps(dict(result='passed', count=len(results), assets=results), indent=2), encoding='utf8')
u.log('DOWNLOADED_AUDIO_VALIDATED 18 assets, no old referencers or redirectors')
