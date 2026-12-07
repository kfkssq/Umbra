"""Run in Saved/ImportUndeadHit/Stage with UE 5.8; relocate through AssetTools."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Stage' and project.parent.name == 'ImportUndeadHit'
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
report = {'moves': [], 'assets': []}
for name in ['Undead_Knight', 'UltimateHitReactionSystem']:
    source, target = '/Game/' + name, '/Game/Asset/' + name
    if not registry.get_assets_by_path(target, recursive=True):
        assert u.EditorAssetLibrary.rename_directory(source, target), source
    assert u.EditorAssetLibrary.save_directory(target, False, True)
    report['moves'].append([source, target])
    for data in registry.get_assets_by_path(target, recursive=True):
        obj = data.get_asset()
        assert obj, str(data.package_name)
        report['assets'].append({'path': str(data.package_name), 'class': str(data.asset_class_path.asset_name)})
(project.parent / 'stage-report.json').write_text(json.dumps(report, indent=2), encoding='utf8')
assert len(report['assets']) == 631, len(report['assets'])
u.log('UNDEAD_HIT_STAGE_COMPLETE')
