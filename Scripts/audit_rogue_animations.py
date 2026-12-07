"""Read-only UE animation inventory; never infers skills from asset names.

In UE Python: import runpy; audit = runpy.run_path(<absolute script path>);
audit['audit_animations']('/Game/Asset/ParagonChosenHero')
The user-selected pack must already be imported. No assets are saved.
"""
import json
from pathlib import Path

import unreal


def audit_animations(asset_root):
    asset_root = asset_root.rstrip('/')
    if not asset_root.startswith('/Game/') or asset_root == '/Game':
        raise ValueError('Provide the specific imported hero package root.')
    paths = unreal.EditorAssetLibrary.list_assets(asset_root, recursive=True,
                                                 include_folder=False)
    if not paths:
        raise RuntimeError('No assets found; import the selected package first.')
    report = {'asset_root': asset_root, 'visual_review': 'pending',
              'skill_design': 'requires_user_decision', 'animations': [], 'errors': []}
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    for path in sorted(paths):
        try:
            data = registry.get_asset_by_object_path(path)
            class_name = str(data.asset_class_path.asset_name)
            if class_name not in ('AnimSequence', 'AnimMontage', 'AnimComposite'):
                continue
            asset = unreal.load_asset(path)
            if asset is None:
                raise RuntimeError('Asset could not be loaded')
            skeleton = asset.get_editor_property('skeleton')
            row = {'path': path, 'class': class_name,
                   'seconds': asset.get_play_length(),
                   'skeleton': skeleton.get_path_name() if skeleton else None,
                   'notifies': [str(event) for event in
                                unreal.AnimationLibrary.get_animation_notify_events(asset)],
                   'visual_review': 'pending', 'approved_skill': None}
            if isinstance(asset, unreal.AnimSequence):
                row['enable_root_motion'] = asset.get_editor_property('enable_root_motion')
                row['additive_type'] = str(asset.get_editor_property('additive_anim_type'))
                base = asset.get_editor_property('ref_pose_seq')
                row['additive_base_sequence'] = base.get_path_name() if base else None
                row['additive_base_type'] = str(asset.get_editor_property('ref_pose_type'))
            report['animations'].append(row)
        except Exception as error:
            report['errors'].append({'path': path, 'error': str(error)})
    report['inventory_complete'] = not report['errors'] and bool(report['animations'])
    output = Path(unreal.Paths.project_saved_dir()) / 'RogueReview'
    output.mkdir(parents=True, exist_ok=True)
    destination = output / (asset_root.replace('/', '_').strip('_') + '_animations.json')
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    unreal.log('ROGUE_ANIMATION_AUDIT ' + str(destination))
    if not report['inventory_complete']:
        unreal.log_warning('Rogue animation inventory incomplete; inspect report errors.')
    return report
