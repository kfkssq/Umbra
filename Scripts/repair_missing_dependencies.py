"""Bounded UE5.8 dependency maintenance. Default is preflight; apply is explicit.

Run in the matching editor Python commandlet with -ApplyDependencyRepairs.
The reviewed package/property allowlist and provenance live in
Docs/DependencyRepairPlan20261208.json. This is not a generic asset cleanup.
"""
import hashlib
import gzip
import json
import re
import shutil
from pathlib import Path
import unreal as u

ROOT = Path(u.Paths.project_dir()).resolve()
OUT = ROOT / 'Saved/DependencyRepair20261208'
OUT.mkdir(exist_ok=True)
PLAN = json.loads((ROOT/'Docs/DependencyRepairPlan20261208.json').read_text(encoding='utf8'))
APPLY = '-ApplyDependencyRepairs' in u.SystemLibrary.get_command_line()
RESUME = '-ResumeDependencyRepairs' in u.SystemLibrary.get_command_line()
assert not RESUME or APPLY
assert not (APPLY and not RESUME and (OUT/'apply.json').exists()), 'Existing repair journal requires verified resume'
LIB = u.UmbraAssetOrganizationLibrary


def write(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')


def state(package):
    rows = LIB.inspect_dependency_references(package, ['*'])
    result = {}
    for row in rows:
        owner, prop, value = row.split(' | ', 2)
        result[owner+' | '+prop] = value
    return result


def digest(values):
    return {k: hashlib.sha256(v.encode('utf8')).hexdigest() for k, v in values.items()}


def snapshot(name, values):
    with gzip.open(OUT/name, 'wt', encoding='utf8') as stream:
        json.dump(digest(values), stream, ensure_ascii=False)
    return name


def bones(values):
    text = next(v for k, v in values.items() if k.endswith(' | ReferenceSkeleton'))
    return {row.split(':', 1)[0]: row.split(':', 1)[1] for row in text.split(';') if row}


def object_path(package):
    return package+'.'+package.rsplit('/', 1)[1]


def recover(package):
    source = ROOT/'Content'/(package[6:]+'.uasset')
    dest = OUT/'Recovery'/source.relative_to(ROOT)
    dest.parent.mkdir(parents=True, exist_ok=True)
    original = hashlib.sha256(source.read_bytes()).hexdigest()
    if not dest.exists():
        shutil.copy2(source, dest)
    assert hashlib.sha256(dest.read_bytes()).hexdigest() == original, 'Existing recovery differs: '+package
    return original


recovery = PLAN['preview_mesh_recovery']
source_state = state(recovery['source'])
source_bones = bones(source_state)
target_bones = bones(state(recovery['skeleton']))
bone_errors = []
for name, data in source_bones.items():
    other = target_bones.get(name)
    if other is None or data.split(':', 1)[0] != other.split(':', 1)[0]:
        bone_errors.append(name+': missing/different parent')
        continue
    a = [float(x) for x in re.findall(r'-?\d+\.?\d*(?:[eE][+-]?\d+)?', data.split(':', 1)[1])]
    b = [float(x) for x in re.findall(r'-?\d+\.?\d*(?:[eE][+-]?\d+)?', other.split(':', 1)[1])]
    if len(a) != len(b) or any(abs(x-y) > .0001 for x, y in zip(a, b)):
        bone_errors.append(name+': different reference transform')
write('preview-bone-check.json', dict(source_bones=len(source_bones), target_bones=len(target_bones), errors=bone_errors))
assert not bone_errors, bone_errors

prefix = '/Game/Asset/TeleportationFX/Demo/Characters/Mannequins/'
MANNY = recovery['target']
QUINN = prefix+'Meshes/SKM_Quinn'
fixed = {
    '/Game/Characters/Heroes/Mannequin/Meshes/SKM_Manny': MANNY,
    '/Game/Characters/Heroes/Mannequin/Meshes/SKM_Quinn': QUINN,
    prefix+'Meshes/SKM_Manny': MANNY,
    prefix+'Meshes/SKM_Manny_Simple': MANNY,
    prefix+'Meshes/SKM_Quinn_Simple': QUINN,
    '/Game/Characters/Mannequins/Meshes/SKM_Manny': '/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple',
    '/Game/Characters/Heroes/Sparrow/Meshes/Sparrow': '/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow',
    '/Game/Characters/Minions/LaneMinions/Meshes/Melee/Minion_Lane_Melee_Dawn': '/Game/ParagonMinions/Characters/Minions/Down_Minions/Meshes/Minion_Lane_Melee_Core_Dawn',
    '/Game/Test/03/CurveAtlas': '/Game/Asset/Barbar/Textures/Curve/CurveAtlas',
    '/Game/SlashTrail/Resource/mesh/ice_twist': '/Game/Asset/TeleportationFX/Resource/mesh/SM_ice_twist',
}

report = json.loads((OUT/'apply.json').read_text(encoding='utf8')) if RESUME else dict(applied=APPLY, packages=[], preview_recovery=recovery)
if RESUME:
    assert [x['package'] for x in report['packages']] == [x['package'] for x in PLAN['packages']]
for index, entry in enumerate(PLAN['packages']):
    package = entry['package']
    asset = u.load_asset(package)
    assert asset and asset.get_class().get_name() == entry['class'], package
    values = state(package)
    for key, value in values.items():
        if key.endswith(' | RetargetSourceAsset') and any(p in value for p in entry['missing']):
            owner = key.split(' | ', 1)[0]
            cached = values.get(owner+' | RetargetSourceAssetReferencePose')
            assert cached == '', 'Nonempty retarget reference pose requires separate review: '+package
    if not RESUME:
        report['packages'].append(dict(package=package, loaded=True,
            initial_snapshot=snapshot(f'{"state-before" if APPLY else "preflight-current"}-{index:02d}.json.gz', values), property_count=len(values)))
    elif report['packages'][index].get('saved'):
        item = report['packages'][index]
        with gzip.open(OUT/item['after_snapshot'], 'rt', encoding='utf8') as stream:
            prior = json.load(stream)
        current = digest(values)
        differences = [k for k in prior.keys() | current.keys() if prior.get(k) != current.get(k)]
        current_sha = hashlib.sha256((ROOT/'Content'/(package[6:]+'.uasset')).read_bytes()).hexdigest()
        if item.get('after_sha256'):
            assert current_sha == item['after_sha256'], 'Saved file changed before resume: '+package
        else:
            assert not differences, 'Saved package changed before resume: '+str(differences[:20])
            item['after_sha256'] = current_sha
        item['resume_reload_property_differences'] = differences
write('preflight.json', report)

if not APPLY:
    u.log('DEPENDENCY_REPAIR_PREFLIGHT_COMPLETE (no saves)')
else:
    # Preserve the exact current user working copies before the first asset write.
    for item in report['packages']:
        if item.get('saved'):
            backup = OUT/'Recovery/Content'/(item['package'][6:]+'.uasset')
            assert hashlib.sha256(backup.read_bytes()).hexdigest() == item['before_sha256']
        else:
            item['before_sha256'] = recover(item['package'])
    write('recovery-manifest.json', report)
    exists = u.EditorAssetLibrary.does_asset_exist(MANNY)
    assert not exists or RESUME, 'Recovery target already exists; use verified resume, not a blind repeat'
    mesh = u.load_asset(MANNY) if exists else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(
        MANNY.rsplit('/', 1)[1], MANNY.rsplit('/', 1)[0], u.load_asset(recovery['source']))
    assert mesh
    if not exists:
        assert LIB.bind_recovered_manny_preview_skeleton(mesh, u.load_asset(recovery['skeleton']))
    assert mesh.get_editor_property('skeleton').get_path_name() == object_path(recovery['skeleton'])
    recovered_state = state(MANNY)
    assert bones(recovered_state) == source_bones, 'Duplicating preview mesh changed reference geometry'
    assert next(v for k,v in recovered_state.items() if k.endswith(' | Materials')) == next(
        v for k,v in source_state.items() if k.endswith(' | Materials')), 'Preview material slots changed'
    if not exists:
        assert u.EditorAssetLibrary.save_loaded_asset(mesh, False)

    allowed = {'PreviewSkeletalMesh', 'PreviewMesh', 'RetargetSourceAsset', 'PathToLevelSequence',
               'LastEditedDocuments', 'ScalarParameterValues', 'TextureStreamingData',
               'bTextureStreamingDataSorted', 'TextureStreamingDataVersion', 'TextureStreamingDataMissingEntries',
               'bCachedDependenciesUpToDate', 'Status'}
    for index, (entry, item) in enumerate(zip(PLAN['packages'], report['packages'])):
        if item.get('saved'):
            continue
        package = entry['package']; asset = u.load_asset(package)
        before = state(package)
        if 'RetargetSourceAsset' in entry['properties']:
            with gzip.open(OUT/item['initial_snapshot'], 'rt', encoding='utf8') as stream:
                original = json.load(stream)
            cache_keys = [k for k in original if k.endswith(' | RetargetSourceAssetReferencePose')]
            assert cache_keys and all(original[k] == hashlib.sha256(b'').hexdigest() for k in cache_keys)
            assert LIB.clear_dependency_retarget_source(asset, list(set(entry['missing'] + list(fixed.values()))))
        for key, value in before.items():
            owner, prop = key.split(' | ', 1)
            if not any(p in value for p in entry['missing']):
                continue
            if prop == 'PathToLevelSequence':
                u.find_object(None, owner).set_editor_property('path_to_level_sequence', u.SoftObjectPath(''))

        if 'TextureStreamingData' in entry['properties']:
            item['removed_streaming_entries'] = LIB.prune_invalid_texture_streaming_entries(asset, entry['missing'])
            assert item['removed_streaming_entries'] > 0
        else:
            replacements = {}
            for old in entry['missing']:
                target = package if 'LastEditedDocuments' in entry['properties'] else fixed.get(old)
                if target and target != old:
                    assert u.EditorAssetLibrary.does_asset_exist(target), target
                    replacements[u.SoftObjectPath(object_path(old))] = u.SoftObjectPath(object_path(target))
            if replacements:
                u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths([asset.get_outer()], replacements)

        after = state(package)
        changed = [k for k in before.keys() | after.keys() if before.get(k) != after.get(k)]
        item['changed_properties_before_save'] = changed
        unexpected = [k for k in changed if k.split(' | ', 1)[1] not in allowed]
        item['unexpected_changes'] = unexpected
        write('apply.json', report)
        assert not unexpected, unexpected
        assert u.EditorAssetLibrary.save_loaded_asset(asset, False), package
        saved = state(package)
        item['changed_properties_after_save'] = [k for k in before.keys() | saved.keys() if before.get(k) != saved.get(k)]
        item['after_snapshot'] = snapshot(f'state-after-{index:02d}.json.gz', saved)
        item['saved'] = True
        item['after_sha256'] = hashlib.sha256((ROOT/'Content'/(package[6:]+'.uasset')).read_bytes()).hexdigest()
        write('apply.json', report)
        with gzip.open(OUT/item['initial_snapshot'], 'rt', encoding='utf8') as stream:
            initial = json.load(stream)
        for key, value in initial.items():
            if key.endswith(' | EffectiveRetargetPose'):
                assert digest(saved).get(key) == value, 'Effective animation reference pose changed: '+package
    u.log('DEPENDENCY_REPAIR_APPLY_COMPLETE')
