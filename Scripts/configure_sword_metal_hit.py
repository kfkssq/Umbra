"""UE-only: select original sword hit layers by victim surface, plus current swing choice."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/SwordMetalHit'
out.mkdir(parents=True, exist_ok=True)
profiles = {}
for material in ('Flesh', 'Metal', 'Wood'):
    base = '/Game/Asset/BattleSoundLibrary/Battle/Sword/Sword_On_' + material + '/' + material + '/'
    sounds = [u.load_asset(base + 'Sword_On_' + material + '_' + material + '_' + str(i)) for i in range(1, 6)]
    assert all(sounds)
    assert all(not s.get_editor_property('looping') and s.get_editor_property('duration') > 0 for s in sounds)
    profiles[material] = sounds
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows = list(library.events)
weapon_types = (u.UmbraWeaponType.ONE_HANDED_SWORD, u.UmbraWeaponType.TWO_HANDED_SWORD, u.UmbraWeaponType.RAPIER)
selected = [e for e in rows if e.event == u.UmbraAudioEvent.HIT and e.match.weapon in weapon_types
    and e.match.surface == u.PhysicalSurface.SURFACE_TYPE_DEFAULT]
assert len(selected) == 3
backup = out / ('DA_Audio_Default_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset')
shutil.copy2(root / 'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset', backup)
report = []
surfaces = dict(Flesh=u.PhysicalSurface.SURFACE_TYPE1, Metal=u.PhysicalSurface.SURFACE_TYPE2, Wood=u.PhysicalSurface.SURFACE_TYPE3)
rows = [e for e in rows if not (e.event == u.UmbraAudioEvent.HIT and e.match.weapon in weapon_types
    and e.match.surface in surfaces.values() and str(e.match.skill_id) == 'None' and str(e.match.character_type) == 'None')]
fields = ('event', 'category', 'spatial', 'volume', 'pitch_min', 'pitch_max', 'probability', 'cooldown', 'global_cooldown', 'attenuation', 'concurrency')
for entry in selected:
    before = [s.get_path_name() for s in entry.sounds]
    # Unspecified targets fall back to flesh; never assume every target is metal.
    entry.set_editor_property('sounds', profiles['Flesh'])
    for material, surface in surfaces.items():
        context = u.UmbraAudioContext()
        context.set_editor_properties(dict(weapon=entry.match.weapon, surface=surface))
        variant = u.UmbraAudioEntry()
        variant.set_editor_properties({field: entry.get_editor_property(field) for field in fields})
        variant.set_editor_properties(dict(match=context, sounds=profiles[material]))
        rows.append(variant)
    report.append(dict(weapon=str(entry.match.weapon), before=before,
        after=[s.get_path_name() for s in entry.sounds], volume=entry.volume,
        pitch_min=entry.pitch_min, pitch_max=entry.pitch_max))
for entry in rows:
    if entry.event == u.UmbraAudioEvent.ATTACK_SWING and str(entry.match.character_type) == 'Player.Greystone':
        entry.set_editor_property('sounds', [u.load_asset('/Game/Asset/Audio/Asset/Attack/swordswing_fast_02')])
library.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(library, False)
enemy_path = '/Game/Blueprints/Enemies/BP_Enemy_Melee_01'
enemy = u.load_asset(enemy_path)
enemy_default = u.get_default_object(enemy.generated_class())
component = enemy_default.get_component_by_class(u.UmbraAudioComponent)
assert component
shutil.copy2(root / 'Content/Blueprints/Enemies/BP_Enemy_Melee_01.uasset', out / ('BP_Enemy_Melee_01_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset'))
component.set_editor_property('hit_surface', u.PhysicalSurface.SURFACE_TYPE2)
assert u.EditorAssetLibrary.save_loaded_asset(enemy, False)
(out / 'configuration.json').write_text(json.dumps(dict(rows=report, backup=str(backup),
    enemy_surface=str(component.hit_surface), enemy_mesh=str(enemy_default.mesh.get_editor_property('skeletal_mesh_asset')),
    profiles={material: [dict(path=s.get_path_name(), duration=s.get_editor_property('duration')) for s in sounds] for material,sounds in profiles.items()}), indent=2), encoding='utf8')
