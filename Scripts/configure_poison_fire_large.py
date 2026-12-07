"""Bind approved center/800 explosion; verify real reaction and bounded cleanup without captures."""
import unreal as u, time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'PoisonFireBinding'
out.mkdir(exist_ok=True)
system = u.load_asset('/Game/Asset/Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Large_001_01')
assert system
report = {'bindings': [], 'checks': [], 'error': ''}
paths = ['/Game/Enemies/DarkKnight/BP_KnightNormal', '/Game/Enemies/DarkKnight/BP_KnightElite',
         '/Game/Enemies/Skeleton/BP_SkeletonNormal', '/Game/Enemies/Skeleton/BP_SkeletonElite']
for path in paths:
    bp = u.load_asset(path)
    status = u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    rules = [status.get_editor_property(k) for k in ['poison_fire_radius', 'poison_fire_minimum_interval']]
    status.set_editor_property('poison_fire_damage_multiplier', .5)
    status.set_editor_property('poison_fire_presentation_class', None)
    status.set_editor_property('poison_fire_effect', system)
    status.set_editor_property('poison_fire_effect_parameters', {'User.EXP_Size': 800.})
    status.set_editor_property('poison_fire_effect_scale', u.Vector(1, 1, 1))
    status.set_editor_property('poison_fire_effect_lifetime', 2.)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    status = u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    assert status.get_editor_property('poison_fire_effect') == system
    assert not status.get_editor_property('poison_fire_presentation_class')
    assert [status.get_editor_property(k) for k in ['poison_fire_radius', 'poison_fire_minimum_interval']] == rules
    assert status.get_editor_property('poison_fire_damage_multiplier') == .5
    report['bindings'].append({'path': path, 'radius_interval': rules, 'skill_element_multiplier': .5})

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(), 't.MaxFPS 30')
L = u.UmbraSkillEditorLibrary
began = time.monotonic()
state = 'start'
index = -1

def finish(error=''):
    report.update(error=error, result='failed' if error else 'passed')
    (out/'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def effects():
    return [c for a in u.GameplayStatics.get_all_actors_of_class(world, u.WorldSettings)
            for c in a.get_components_by_class(u.NiagaraComponent) if c.get_asset() == system]

def next_enemy():
    global index, enemy, stamp, components
    index += 1
    if index == len(targets): finish(); return
    enemy = targets[index]
    for name, value in [('MaxHealth', 10000.), ('Health', 10000.), ('HealthRegen', 0.),
                        ('Shield', 0.), ('Toughness', 0.), ('DodgeChance', 0.), ('BlockChance', 0.)]:
        L.set_skill_test_attribute(enemy, name, value)
    assert not effects(), 'leftover explosions'
    first, second = (7, 3) if index % 2 == 0 else (3, 7)
    assert L.apply_elemental_status_test_hit(player, enemy, 10., first)
    assert L.apply_elemental_status_test_hit(player, enemy, 10., second)
    components = effects()
    assert len(components) == 1, 'expected one explosion, got ' + str(len(components))
    assert (components[0].get_world_location() - enemy.get_actor_location()).length() < 1., 'not at center'
    asc = enemy.get_umbra_ability_system_component()
    for tag_name in ['State.Burning', 'State.Poisoned']:
        tag = u.GameplayTag(); tag.import_text('(TagName="' + tag_name + '")')
        assert asc.get_gameplay_tag_count(tag) == 0, 'reaction left ' + tag_name
    report['checks'].append(enemy.get_class().get_path_name() + ': ' + str(first) + '->' + str(second) + ', one centered Niagara, both statuses cleared')
    stamp = u.GameplayStatics.get_time_seconds(world)

def tick(dt):
    global state, world, player, targets
    try:
        assert time.monotonic() - began < 150, 'timeout'
        if state == 'start':
            level.editor_request_begin_play(); state = 'wait'; return
        if state == 'wait':
            if time.monotonic() - began < 10 or not level.is_in_play_in_editor(): return
            world = editor.get_game_world()
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            enemies = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter)
            for e in enemies: e.set_editor_property('ai_behavior_enabled', False)
            targets = [next(e for e in enemies if e.get_actor_label() == 'Formation_' + key + '_R3C2')
                       for key in ['KnightNormal', 'KnightElite', 'SkeletonNormal', 'SkeletonElite']]
            targets = [e for e in targets for _ in range(2)]
            state = 'check'; next_enemy(); return
        if u.GameplayStatics.get_time_seconds(world) - stamp > 2.5:
            assert not effects(), 'explosion component leaked'
            assert all(not u.SystemLibrary.is_valid(c) for c in components), 'component not destroyed'
            report['checks'].append('component destroyed after 2 seconds')
            next_enemy()
    except Exception:
        finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
