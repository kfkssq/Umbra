"""Read-only UE 5.8 Editor validation for the 2026-11-15 external VFX import.

Run with UnrealEditor-Cmd Umbra.uproject -run=pythonscript
-script=<this file> -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities.
NullRHI validates loading/references, not rendered Niagara output or PIE.
"""
import collections
import json
from pathlib import Path
import unreal as u

ROOTS = ['/Game/Asset/ProjectileHitVFX', '/Game/Asset/NiagaeaBigVFXPack',
         '/Game/Asset/FANVFXCollection2', '/Game/Asset/TeleportationFX']
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
report = {'expected_packages': 1032, 'packages': 0, 'classes': {},
          'inventory': [],
          'failed_load': [], 'missing_hard_dependencies': [],
          'missing_soft_dependencies': [], 'roots': ROOTS}
counts = collections.Counter()
packages = set()
hard = u.AssetRegistryDependencyOptions(
    include_hard_package_references=True, include_soft_package_references=False)
soft = u.AssetRegistryDependencyOptions(
    include_hard_package_references=False, include_soft_package_references=True)
for root in ROOTS:
    for data in registry.get_assets_by_path(root, recursive=True):
        package = str(data.package_name)
        packages.add(package)
        counts[str(data.asset_class_path.asset_name)] += 1
        report['inventory'].append({'package': package, 'class': str(data.asset_class_path.asset_name)})
        asset = data.get_asset()
        if not asset:
            report['failed_load'].append(package)
        for options, key in [(hard, 'missing_hard_dependencies'),
                             (soft, 'missing_soft_dependencies')]:
            for dep in (registry.get_dependencies(package, options) or []):
                path = str(dep)
                if path.startswith('/Game/') and not registry.get_assets_by_package_name(path):
                    report[key].append([package, path])
report['packages'] = len(packages)
report['classes'] = dict(counts)
report['passed'] = (len(packages) == report['expected_packages']
                    and not report['failed_load']
                    and not report['missing_hard_dependencies'])
output = Path(u.Paths.project_saved_dir()) / 'VFXImport/umbra-validation.json'
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2), encoding='utf-8')
assert report['passed'], report
u.log('UMBRA_EXTERNAL_VFX_LOAD_VALIDATION_PASSED')



