"""Retired 2026-12-02 dungeon samples. Audit by default; -ApplyRetiredDungeons applies.

Run in UE 5.8 PythonScript commandlet. Vendor source maps are deliberately retained.
"""
import hashlib
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/ProjectCleanup'
out.mkdir(parents=True, exist_ok=True)
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(True, True, True, True, True)
prefixes = ('/Game/Dungeons/AshenMonastery/', '/Game/Dungeons/HallowedDepths/')
assets = registry.get_assets_by_path('/Game', recursive=True)
targets = {str(a.package_name): a for a in assets if str(a.package_name).startswith(prefixes)}
approved = {
    '/Game/Dungeons/AshenMonastery/' + path for path in (
        'Maps/L_AshenMonastery_Greybox', 'Maps/L_AshenVigil_Demo', 'Maps/L_AshenVigil_Rogue',
        'Materials/M_Greybox_Boss', 'Materials/M_Greybox_Floor', 'Materials/M_Greybox_Path',
        'Materials/M_Greybox_Side', 'Materials/M_Greybox_Wall')
} | {
    '/Game/Dungeons/HallowedDepths/' + path for path in (
        'Maps/L_HallowedDepths_CombatLab', 'Maps/L_HallowedDepths_CombatShowcase',
        'Maps/L_HallowedDepths_DungeonSkeleton', 'Maps/L_HallowedDepths_LinearDemo',
        'Maps/L_HallowedDepths_ModularSamples', 'Review/M_Samples_Backdrop')
}
assert set(targets) <= approved, 'New assets are outside the retired sample whitelist'
external = {p: [str(r) for r in registry.get_referencers(p, options) or []
                if str(r) not in targets] for p in targets}
external = {p: refs for p, refs in external.items() if refs}
report = dict(targets=sorted(targets), external_referencers=external, deleted=[], failed=[])
assert not external, external
assert len(targets) in (0, 8, 14), 'Unexpected asset scope; review before deleting'
if '-ApplyRetiredDungeons' in u.SystemLibrary.get_command_line():
    # Keep a small recovery copy while freeing the large staging/build copies separately.
    manifest = []
    for p, a in targets.items():
        suffix = '.umap' if str(a.asset_class_path.asset_name) == 'World' else '.uasset'
        source = root / 'Content' / (p[6:] + suffix)
        dest = out / 'DungeonRecovery' / source.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        assert source.is_file()
        if not dest.exists():
            shutil.copy2(source, dest)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert hashlib.sha256(dest.read_bytes()).hexdigest() == digest
        manifest.append(dict(path=str(source.relative_to(root)), bytes=source.stat().st_size, sha256=digest))
    if not (out / 'dungeon-recovery.json').exists():
        (out / 'dungeon-recovery.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    report['native_deleted_count'] = u.UmbraAssetOrganizationLibrary.delete_retired_dungeon_samples()
    for p in targets:
        base = root / 'Content' / p[6:]
        report['failed' if base.with_suffix('.umap').exists() or base.with_suffix('.uasset').exists()
               else 'deleted'].append(p)
(out / 'dungeons.json').write_text(json.dumps(report, indent=2), encoding='utf8')
assert not report['failed'], report['failed']
u.log('RETIRED_DUNGEONS_COMPLETE ' + str(len(report['deleted'])))
u.SystemLibrary.quit_editor()
