"""Fresh UE editor session: reference/load checks and enemy animation PIE smoke.

Run with -ExecutePythonScript, not the Python commandlet; does not save assets.
"""
import json
import time
import traceback
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()).resolve() / 'ParagonMinionsCleanup'
plan = json.loads((out / 'approved-plan.json').read_text(encoding='utf-8-sig'))
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(True, True, True, True, True)
retained = set(plan['retained'])
removed = set(plan['candidates'])
actual = {str(a.package_name) for a in registry.get_assets_by_path('/Game/ParagonMinions', recursive=True)}
state = dict(result='running', exact_retained_set=actual == retained, missing_references=[], failed_load=[], montages=[])
for data in registry.get_assets_by_path('/Game', recursive=True):
    package = str(data.package_name)
    for dep in registry.get_dependencies(package, options) or []:
        dep = str(dep)
        if dep.startswith('/Game/ParagonMinions/') and dep not in actual:
            state['missing_references'].append([package, dep])
for package in sorted(retained | set(plan['external_references'])):
    if not u.load_asset(package):
        state['failed_load'].append(package)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
started = time.monotonic()
stage = 0
stamp = started
enemy = None
montages = [u.load_asset('/Game/Blueprints/Enemies/Animation/' + name) for name in
            ('AM_Enemy_BasicAttack', 'AM_Enemy_HitReact_Front', 'AM_Enemy_Death')]
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0], previous[1], bool(previous[2]))
    (out / 'verification.json').write_text(json.dumps(state, indent=2), encoding='utf-8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(delta):
    global stage, stamp, enemy
    try:
        now = time.monotonic()
        assert now - started < 120, 'PIE timeout'
        if stage == 0:
            assert state['exact_retained_set'], 'Retained package mismatch'
            assert not state['missing_references'], 'Dangling pack references'
            assert not state['failed_load'] and all(montages), 'Asset load failed'
            level.editor_request_begin_play()
            stage = 1
        elif stage == 1 and level.is_in_play_in_editor() and now - started > 8:
            world = editor.get_game_world()
            enemies = u.GameplayStatics.get_all_actors_of_class(world, u.UmbraEnemyCharacter)
            assert enemies, 'No enemies in prototype PIE'
            enemy = enemies[0]
            state['enemy_count'] = len(enemies)
            state['mesh'] = enemy.mesh.get_skinned_asset().get_path_name()
            assert 'Minion_Lane_Melee_Core_Dawn' in state['mesh']
            assert enemy.mesh.get_anim_instance(), 'Missing animation instance'
            enemy.set_editor_property('ai_behavior_enabled', False)
            stage = 2
            stamp = now - 5
        elif 2 <= stage <= 4 and now - stamp > 3:
            montage = montages[stage - 2]
            duration = enemy.play_anim_montage(montage)
            assert duration > 0, 'Cannot play ' + montage.get_name()
            state['montages'].append(dict(asset=montage.get_path_name(), duration=duration))
            stage += 1
            stamp = now
        elif stage == 5 and now - stamp > 3:
            level.editor_request_end_play()
            stage = 6
        elif stage == 6 and not level.is_in_play_in_editor():
            state['clean_end_pie'] = True
            finish()
    except Exception:
        finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)
