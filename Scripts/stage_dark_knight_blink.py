"""Run in the isolated Stage project only; preserve source roots before UE relocation."""
import unreal as u
import json
from pathlib import Path

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Stage' and project.parent.name == 'ImportDarkKnightBlink'
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
report = {'inventory': [], 'moves': []}
for root in ['/Game/IronSpear_Content', '/Game/BlinkAndDashVFX']:
    for data in registry.get_assets_by_path(root, recursive=True):
        obj = data.get_asset()
        assert obj, str(data.package_name)
        row = {'path': str(data.package_name), 'class': str(data.asset_class_path.asset_name)}
        if isinstance(obj, u.AnimSequence):
            row['length'] = obj.get_play_length()
            row['skeleton'] = obj.get_editor_property('skeleton').get_path_name()
        if isinstance(obj, u.SkeletalMesh):
            row['skeleton'] = obj.get_editor_property('skeleton').get_path_name()
            row['material_slots'] = len(obj.get_editor_property('materials'))
        report['inventory'].append(row)
(project.parent / 'source-audit.json').write_text(json.dumps(report, indent=2), encoding='utf8')
for source, target in [('/Game/IronSpear_Content','/Game/Asset/DarkKnight01/IronSpear_Content'),('/Game/BlinkAndDashVFX','/Game/Asset/BlinkAndDashVFX')]:
    assert not u.EditorAssetLibrary.does_directory_exist(target)
    assert u.EditorAssetLibrary.rename_directory(source, target), source
    assert u.EditorAssetLibrary.save_directory(target, False, True)
    report['moves'].append([source, target])
(project.parent / 'stage-report.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('DARK_KNIGHT_BLINK_STAGE_COMPLETE')
