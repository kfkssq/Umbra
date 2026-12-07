"""Read-only skeleton, animation and Blueprint inspection; never saves assets."""
import unreal as u
import json
from pathlib import Path
from collections import Counter

r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
report = {'meshes': {}, 'animations': [], 'blueprints': [], 'rig_bones': []}
root = '/Game/Asset/UltimateHitReactionSystem'
for label, path in {
    'knight': '/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight',
    'knight_cloth': '/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight_Cloth',
    'manny': root + '/Demo/Mannequins/Meshes/SKM_Manny',
}.items():
    mesh = u.load_asset(path)
    c = u.SkeletalMeshComponent()
    c.set_skeletal_mesh_asset(mesh)
    bones = [str(c.get_bone_name(i)) for i in range(c.get_num_bones())]
    sk = mesh.get_editor_property('skeleton')
    row = {'path': path, 'skeleton': sk.get_path_name(), 'bones': bones,
           'parents': {b: str(c.get_parent_bone(b)) for b in bones},
           'physics_asset': str(mesh.get_editor_property('physics_asset'))}
    try:
        row['compatible_skeletons'] = [str(x) for x in sk.get_editor_property('compatible_skeletons')]
    except Exception as e:
        row['compatible_query'] = str(e)
    report['meshes'][label] = row
for a in r.get_assets_by_path(root, recursive=True):
    kind = str(a.asset_class_path.asset_name)
    path = str(a.package_name)
    if kind in ('AnimSequence', 'AnimMontage', 'AnimBlueprint'):
        obj = a.get_asset()
        row = {'path': path, 'class': kind}
        sk = obj.get_editor_property('target_skeleton' if kind == 'AnimBlueprint' else 'skeleton')
        row['skeleton'] = sk.get_path_name() if sk else None
        if kind == 'AnimSequence':
            row['length'] = obj.get_play_length()
            row['additive'] = str(obj.get_editor_property('additive_anim_type'))
            row['root_motion'] = obj.get_editor_property('enable_root_motion')
        if kind == 'AnimMontage':
            row['slots'] = [str(x.get_editor_property('slot_name')) for x in obj.get_editor_property('slot_anim_tracks')]
        report['animations'].append(row)
    if kind == 'Blueprint':
        bp = a.get_asset()
        cls = bp.generated_class()
        row = {'path': path}
        if cls:
            cdo = u.get_default_object(cls)
            row['members'] = [x for x in dir(cdo) if any(t in x.lower() for t in ['hit','react','bone','damage','rig','montage','warp'])]
        report['blueprints'].append(row)
rig = u.load_asset(root + '/CR_IKHitReaction')
try:
    report['rig_bones'] = [str(k.name) for k in rig.hierarchy.get_all_keys() if str(k.type).endswith('BONE: 1>') or 'BONE' in str(k.type)]
except Exception as e:
    report['rig_inspection'] = str(e)
report['counts'] = dict(Counter(x['class'] for x in report['animations']))
out = Path(u.Paths.project_saved_dir()) / 'ImportUndeadHit/compatibility.json'
out.write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('UNDEAD_HIT_COMPATIBILITY_AUDIT_COMPLETE')
