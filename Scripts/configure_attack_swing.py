"""Restore Greystone's selected fast_02 sword whoosh through UE only."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/AttackSwing'
out.mkdir(parents=True, exist_ok=True)
path = '/Game/Asset/Audio/Libraries/DA_Audio_Default'
lib = u.load_asset(path)
assert lib
rows = list(lib.events)
selected = [e for e in rows if e.event == u.UmbraAudioEvent.ATTACK_SWING
            and str(e.match.character_type) == 'Player.Greystone']
assert len(selected) == 1
entry = selected[0]
before = [s.get_path_name() for s in entry.sounds]
sounds = [u.load_asset('/Game/Asset/Audio/Asset/Attack/' + name)
          for name in ('swordswing_fast_02',)]
assert all(sounds) and all(not s.get_editor_property('looping') and s.get_editor_property('duration') > 0 for s in sounds)
attenuation = u.load_asset('/Game/Skills/Greystone/Audio/Damage/ATT_DamageImpact')
assert attenuation
backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True)
shutil.copy2(root / 'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset', backup)
entry.set_editor_properties(dict(sounds=sounds, volume=.85, pitch_min=.96, pitch_max=1.04,
    probability=1., cooldown=.03, global_cooldown=0., attenuation=attenuation))
lib.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(lib, False)
# Legacy prototypes predate WeaponType; Unknown masks the character fallback after equip.
fixed_types = {}
for item_path, weapon_type in {
    '/Game/Items/Weapons/DA_Item_TestSword': u.UmbraWeaponType.ONE_HANDED_SWORD,
    '/Game/Items/Weapons/DA_Item_TestMace': u.UmbraWeaponType.ONE_HANDED_MACE,
    '/Game/Items/Tests/RandomM4/DA_Item_DamageSword': u.UmbraWeaponType.ONE_HANDED_SWORD,
    '/Game/Items/Tests/RandomMVP/DA_Item_RandomSword': u.UmbraWeaponType.ONE_HANDED_SWORD,
}.items():
    item = u.load_asset(item_path)
    assert item and item.weapon
    assert item.weapon_type in (u.UmbraWeaponType.UNKNOWN, weapon_type), item_path
    if item.weapon_type == u.UmbraWeaponType.UNKNOWN:
        source = root / 'Content' / (item_path.removeprefix('/Game/') + '.uasset')
        shutil.copy2(source, backup / source.name)
        item.set_editor_property('weapon_type', weapon_type)
        assert u.EditorAssetLibrary.save_loaded_asset(item, False)
    fixed_types[item_path] = str(item.weapon_type)
bp = u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter')
component = u.get_default_object(bp.generated_class()).get_component_by_class(u.UmbraAudioComponent)
report = dict(before=before, sounds=[dict(path=s.get_path_name(), duration=s.get_editor_property('duration')) for s in sounds],
    default_weapon=str(component.default_weapon), character_type=str(component.character_type),
    override=str(component.library_override), attenuation=attenuation.get_path_name(), backup=str(backup), fixed_types=fixed_types)
(out / 'configuration.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('ATTACK_SWING_CONFIGURED ' + json.dumps(report))


