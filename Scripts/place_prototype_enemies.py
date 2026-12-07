"""Add the three implemented ARPG variants to the usual prototype map, idempotently.

Run through UE 5.8 Editor Python. Only saves L_Prototype; preserves existing actors
and Blueprint/Definition tuning. Positions are centimeters relative to PlayerStart.
"""
import json
from pathlib import Path
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert not level.is_in_play_in_editor()
assert level.load_level('/Game/Maps/L_Prototype')
existing = actors.get_all_level_actors()
start = next(a for a in existing if isinstance(a, u.PlayerStart))
origin = start.get_actor_location()
report = {'map': '/Game/Maps/L_Prototype', 'enemies': []}
with u.ScopedEditorTransaction('Place prototype ARPG enemy samples'):
    for i, (kind, x, y) in enumerate([
        ('Soldier', -900, 1600), ('Raider', 0, 2000), ('Elite', 900, 1600)
    ]):
        label = 'Prototype_ARPG_' + kind
        cls = u.EditorAssetLibrary.load_blueprint_class('/Game/Enemies/DarkKnight/BP_DK_' + kind)
        assert cls
        matches = [a for a in existing if a.get_actor_label() == label]
        assert len(matches) <= 1, label
        pos = origin + u.Vector(x, y, 8)
        enemy = matches[0] if matches else actors.spawn_actor_from_class(cls, pos)
        assert enemy and enemy.get_class() == cls
        enemy.set_actor_location(pos, False, True)
        enemy.set_actor_rotation(u.Rotator(pitch=0, yaw=-90, roll=0), False)
        enemy.set_actor_label(label)
        enemy.set_folder_path('Testing/NewEnemies')
        enemy.set_editor_property('appearance_seed', 100 + i)
        # User requested passive samples while reviewing enemy classification/appearance.
        enemy.set_editor_property('ai_behavior_enabled', False)
        report['enemies'].append({'label': label, 'class': cls.get_path_name(),
                                  'position': [pos.x, pos.y, pos.z],
                                  'definition': enemy.definition.get_path_name()})
    nav = [a for a in existing if isinstance(a, u.RecastNavMesh)]
    assert nav, 'Expected existing prototype navigation'
    for a in nav:
        report.setdefault('previous_navigation', []).append({
            'runtime': str(a.get_editor_property('runtime_generation')),
            'force_rebuild_on_load': a.get_editor_property('force_rebuild_on_load')})
        a.set_editor_property('runtime_generation', u.RuntimeGenerationType.DYNAMIC)
        a.set_editor_property('force_rebuild_on_load', True)
    assert level.save_current_level()
out = Path(u.Paths.project_saved_dir()).resolve() / 'PrototypeEnemies'
out.mkdir(exist_ok=True)
(out / 'placement.json').write_text(json.dumps(report, indent=2), encoding='utf8')
