"""Repair missing source-pack preview mesh soft references through UE only."""
import json
from pathlib import Path
import unreal as u

project = Path(u.Paths.project_dir()).resolve()
assert project.name == 'Umbra'
report = json.loads((project / 'Saved/ImportUndeadHit/verification.json').read_text())
root = '/Game/Asset/UltimateHitReactionSystem/Demo/Mannequins/Meshes/'
known = {
    '/Game/UltimateHitReactionAnimation/Mannequins/Meshes/SKM_Manny',
    '/Game/FirstPersonArms/Character/Mesh/SKM_Mannequin',
    '/Game/UltimateHitReactionSystem/Mannequins/Meshes/SKM_Quinn',
    '/Game/Characters/Heroes/Mannequin/Meshes/SKM_Manny',
}
def object_path(package):
    return u.SoftObjectPath(package + '.' + package.rsplit('/', 1)[1])
changes = []
for package, missing in report['missing']:
    assert package.startswith('/Game/Asset/UltimateHitReactionSystem/')
    assert missing in known, missing
    mesh = 'SK_Mannequin_Arms' if ('Arms_Skeleton' in package or 'FP_Rifle_Jump' in package) else 'SKM_Manny'
    target = root + mesh
    assert u.EditorAssetLibrary.does_asset_exist(target)
    asset = u.load_asset(package)
    u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths(
        [asset.get_outermost()], {object_path(missing): object_path(target)})
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
    changes.append([package, missing, target])
(project / 'Saved/ImportUndeadHit/preview-repairs.json').write_text(json.dumps(changes, indent=2), encoding='utf8')
u.log('UNDEAD_HIT_PREVIEWS_REPAIRED')
