"""UE 5.8 commandlet: audit by default; -ApplyMinionCleanup deletes unused pack assets.

All assets outside this pack and runtime Source/Config literals are retention roots.
Deletion is exclusively through EditorAssetLibrary, after a local recovery backup.
"""
import json
import re
import shutil
import hashlib
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/ParagonMinionsCleanup'
out.mkdir(parents=True, exist_ok=True)
prefix = '/Game/ParagonMinions/'
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(True, True, True, True, True)
assets = registry.get_assets_by_path('/Game', recursive=True)
packages = {str(a.package_name) for a in assets}
targets = {p for p in packages if p.startswith(prefix)}
deps = {p: {str(d) for d in registry.get_dependencies(p, options) or []} for p in packages}
roots = packages - targets
for folder in ('Source', 'Config'):
    for file in (root / folder).rglob('*'):
        if file.suffix not in ('.cpp', '.h', '.ini'):
            continue
        if file.name == 'UmbraAssetOrganizationLibrary.cpp':
            continue  # This cleanup tool's explicit delete whitelist is not runtime use.
        for path in re.findall(r'/Game/[A-Za-z0-9_/\-]+', file.read_text(encoding='utf-8', errors='replace')):
            roots.update(p for p in targets if p == path or p.startswith(path.rstrip('/') + '/'))
reachable = set()
pending = list(roots)
while pending:
    p = pending.pop()
    if p in reachable:
        continue
    reachable.add(p)
    pending.extend(deps.get(p, set()) - reachable)
keep = targets & reachable
remove = targets - keep
report = dict(total=len(targets), retained=sorted(keep), candidates=sorted(remove),
              external_references={p: sorted(deps[p] & targets) for p in sorted(roots) if deps.get(p, set()) & targets},
              retained_dependencies={p: sorted(deps[p] & targets) for p in sorted(keep)},
              deleted=[], failed=[])
report['bytes'] = sum(f.stat().st_size for p in remove for f in (root / 'Content' / p[6:]).parent.glob(p.rsplit('/', 1)[1] + '.*'))
(out / 'plan.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
if '-ApplyMinionCleanup' in u.SystemLibrary.get_command_line():
    approved = json.loads((out / 'approved-plan.json').read_text(encoding='utf-8-sig'))
    assert remove <= set(approved['candidates']), 'Candidate set exceeds approved plan'
    assert sorted(keep) == approved['retained'], 'Retention set differs from approved plan'
    assert targets and keep and remove
    assert not any(deps[p] & remove for p in reachable if p in deps)
    manifest_path = out / 'backup-manifest.json'
    backup_manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else []
    for entry in backup_manifest:
        assert hashlib.sha256((out / 'Backup' / entry['path']).read_bytes()).hexdigest() == entry['sha256']
    backed_up = {entry['path'] for entry in backup_manifest}
    for p in set(approved['candidates']) - targets:
        assert any(Path(e).with_suffix('').as_posix() == 'Content/' + p[6:] for e in backed_up), 'Missing recovery backup: ' + p
    for p in sorted(remove):
        base = root / 'Content' / p[6:]
        sources = list(base.parent.glob(base.name + '.*'))
        assert sources, 'Missing source package: ' + p
        for source in sources:
            dest = out / 'Backup' / source.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                shutil.copy2(source, dest)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            assert hashlib.sha256(dest.read_bytes()).hexdigest() == digest, str(dest)
            if str(source.relative_to(root)) not in backed_up:
                backup_manifest.append(dict(path=str(source.relative_to(root)), bytes=source.stat().st_size, sha256=digest))
    (out / 'backup-manifest.json').write_text(json.dumps(backup_manifest, indent=2), encoding='utf-8')
    # Load the approved remainder before deleting it as one group. Deleting
    # interconnected vendor packages individually can invalidate later loads.
    loaded = []
    for p in sorted(remove):
        asset = u.load_asset(p)
        if asset:
            loaded.append(asset)
        else:
            report['failed'].append(p)
    obsolete_rigs = {
        '/Game/ParagonMinions/Characters/Minions/White_Camp_Minion/Meshes/Orion_Proto_Retarget',
        '/Game/ParagonMinions/FX/SkeletalMeshes/Orion_Proto_Retarget'}
    (out / 'load-failures.json').write_text(json.dumps(report['failed']), encoding='utf-8')
    assert set(report['failed']) <= obsolete_rigs, 'Could not load approved candidates'
    deleted_count = u.UmbraAssetOrganizationLibrary.delete_unused_minion_assets(loaded)
    assert deleted_count >= 0, 'Editor dependency guard refused deletion: ' + str(deleted_count)
    u.UmbraAssetOrganizationLibrary.delete_obsolete_minion_rigs()
    def package_on_disk(p):
        base = root / 'Content' / p[6:]
        return base.with_suffix('.uasset').exists() or base.with_suffix('.umap').exists()
    # Python still holds the deleted UObjects until shutdown; inspect disk here
    # and use a fresh editor for authoritative registry/load/PIE validation.
    report['failed'] = [p for p in approved['candidates'] if package_on_disk(p)]
    report['deleted'] = [p for p in approved['candidates'] if not package_on_disk(p)]
    report['failed_load'] = [p for p in sorted(keep) if not u.load_asset(p)]
    report['remaining_candidates'] = [p for p in sorted(remove) if package_on_disk(p)]
    (out / 'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    assert not report['failed'] and not report['failed_load'] and not report['remaining_candidates']
u.log('UMBRA_MINIONS_CLEANUP_COMPLETE ' + str(len(remove)))
u.SystemLibrary.quit_editor()
