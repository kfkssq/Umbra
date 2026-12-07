"""Audit/move small web-sourced sound folders using Unreal asset APIs only.

Default is read-only audit. Pass -AudioMove in the editor command line to migrate.
"""
import datetime
import hashlib
import json
import shutil
from pathlib import Path
import unreal as u

NAMES = ['DragonStudioEpicSpellImpact', 'DragonStudioFireSpellImpact', 'DragonStudioHardHeavyImpact',
    'FloraphonicReverseWhoosh', 'Freesound', 'GFXSoundsSuperhero', 'LordSonnyPunchRock',
    'LordSonnyRockCinematic', 'MidimagicianFire', 'MixkitLava', 'MusicForVideoWhoosh',
    'QvantorWhooshDeepHeavy', 'RyusaMagicShield', 'SFXMintMagicDebuff', 'SFXMintVolcano',
    'Squirrel404LargeSword', 'TheMediaGuyEarthquake', 'UltraaxviiSwordContact']
root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/DownloadedAudioOrganization'
out.mkdir(parents=True, exist_ok=True)
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)
assets = []
moving = '-AudioMove' in u.SystemLibrary.get_command_line()
prior = {a['old']: a for a in json.loads((out / 'audit.json').read_text(encoding='utf8'))['assets']} if moving else {}
for name in NAMES:
    old_root = '/Game/Asset/' + name
    new_root = '/Game/Asset/DownloadedAudio/' + name
    for data in registry.get_assets_by_path(old_root, recursive=True):
        assert str(data.asset_class_path.asset_name) == 'SoundWave', str(data)
        old = str(data.package_name)
        new = new_root + old[len(old_root):]
        assert not u.EditorAssetLibrary.does_asset_exist(new), new
        sound = data.get_asset()
        assert sound
        # SoundExporterWAV creates temporary SoundWave objects. Never export in the
        # migration process: directory rename would also pick up those temporaries.
        if moving:
            pcm_hash = prior[old]['pcm_sha256']
        else:
            exported = out / (str(data.asset_name) + '.wav')
            task = u.AssetExportTask()
            task.set_editor_properties(dict(object=sound, filename=str(exported), automated=True, prompt=False,
                replace_identical=True, exporter=u.SoundExporterWAV()))
            assert u.Exporter.run_asset_export_task(task)
            pcm_hash = hashlib.sha256(exported.read_bytes()).hexdigest()
        assets.append(dict(old=old, new=new, duration=sound.get_editor_property('duration'),
            pcm_sha256=pcm_hash,
            referencers=[str(p) for p in registry.get_referencers(old, options)]))
assert len(assets) == 18, len(assets)
report = dict(assets=assets, asset_tools_fixup_methods=[n for n in dir(u.AssetToolsHelpers.get_asset_tools()) if 'fix' in n.lower()])
(out / 'audit.json').write_text(json.dumps(report, indent=2), encoding='utf8')
if '-AudioMove' in u.SystemLibrary.get_command_line():
    backup = out / ('Backup-' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    packages = {a['old'] for a in assets} | {p for a in assets for p in a['referencers'] if p.startswith('/Game/')}
    for package in packages:
        for extension in ('.uasset', '.umap'):
            rel = Path(package.removeprefix('/Game/') + extension)
            source = root / 'Content' / rel
            if source.exists():
                target = backup / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    report['backup'] = str(backup)
    report['moved'] = []
    (out / 'move.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    # Loading referencers lets the editor update their hard references during rename.
    for package in sorted(packages - {a['old'] for a in assets}):
        assert u.load_asset(package), package
    for name in NAMES:
        assert u.EditorAssetLibrary.rename_directory('/Game/Asset/' + name, '/Game/Asset/DownloadedAudio/' + name), name
        report['moved'].append(name)
        (out / 'move.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    for package in sorted(packages - {a['old'] for a in assets}):
        assert u.EditorAssetLibrary.save_asset(package, only_if_is_dirty=False), package
    u.log('DOWNLOADED_AUDIO_MOVED')
