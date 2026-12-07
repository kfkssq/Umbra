"""Bind approved poison defaults. One-time broken-import recovery requires -RepairPoisonFromArchive."""
import unreal as u
from pathlib import Path
import json, hashlib, subprocess
out = Path(u.Paths.project_saved_dir()).resolve() / 'PoisonStatus'
out.mkdir(exist_ok=True)
# Extract originals only into Saved. C++ loads/duplicates and UE saves the target;
# no binary files are copied over Content assets.
repair = '-RepairPoisonFromArchive' in u.SystemLibrary.get_command_line()
if repair:
    target_file = Path(u.Paths.project_content_dir()) / 'Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison.uasset'
    assert hashlib.sha256(target_file.read_bytes()).hexdigest().upper() == '93DB18FEBDC334384C8749C64F0E05F513D4FE9C80EF30B7B0BBD8D511E9943F', 'Recovery is only for the original broken import; preserve an already repaired or edited asset'
    sources = json.loads((Path(u.Paths.project_dir()).resolve() / 'Docs/NeutralVFXSources.json').read_text(encoding='utf-8-sig'))
    source = next(row for row in sources if row['archive'].endswith('BuffLoop.rar'))
    archive = Path(source['archive'])
    assert hashlib.sha256(archive.read_bytes()).hexdigest().lower() == source['sha256'].lower(), 'Source archive hash changed'
    extraction = out / 'ArchiveInspection'
    extraction.mkdir(exist_ok=True)
    subprocess.run(['tar', '-xf', str(archive), '-C', str(extraction),
        'BuffLoop/NS/Vfx_GpuVolumetricPoison.uasset',
        'BuffLoop/__GenericSource/NE/NMS_infiniteDeactivate.uasset'], check=True)
    report = u.UmbraSkillEditorLibrary.refresh_poison_status_system(True)
    (out / 'refresh.txt').write_text(report, encoding='utf-8')
    assert 'Valid=1 Ready=1' in report, 'Poison system still fails compilation; see refresh.txt and editor log'
system = u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison')
assert system
if repair: assert u.EditorAssetLibrary.save_loaded_asset(system, False)
bp = u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
assert bp
cdo = u.get_default_object(bp.generated_class())
component = cdo.get_editor_property('statuses')
assert component
component.set_editor_property('poisoned_effect', system)
component.set_editor_property('frozen_effect', None)
component.set_editor_property('burning_effect', None)
# Vendor simulation's SourceOffset is measured from the feet, not capsule center.
component.set_editor_property('effect_offset', u.Vector(0, 0, -cdo.get_editor_property('capsule_component').get_unscaled_capsule_half_height()))
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log('POISON_STATUS_VFX_SAVED')
