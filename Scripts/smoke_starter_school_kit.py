"""Rendered PIE smoke: all 36 starters equip and resolve their intended school."""
import json
import time
import traceback
from pathlib import Path
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
started = time.monotonic()
state = {'stage': 'start'}
out = Path(u.Paths.project_saved_dir()) / 'StarterPreview'
out.mkdir(exist_ok=True)
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'school_kit_pie.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    try:
        assert time.monotonic() - started < 120, 'PIE timed out'
        if state['stage'] == 'start':
            level.editor_request_begin_play()
            state['stage'] = 'wait'
            return
        if not level.is_in_play_in_editor() or time.monotonic() - started < 8:
            return
        world = editor.get_game_world()
        owner = u.GameplayStatics.get_player_character(world, 0).player_state
        inventory = owner.get_inventory_component()
        equipment = owner.get_equipment_component()
        items = list(inventory.get_snapshot().items)
        assert len(items) == 42, len(items)
        combinations = set()
        for item in items:
            if item.definition.item_category == u.UmbraItemCategory.ACCESSORY:
                continue  # Six evade talismans have their own equip/order PIE coverage.
            slot = item.definition.get_allowed_equipment_slots()[0]
            assert owner.equip_from_inventory(slot, item.instance_id) == u.UmbraTransferResult.SUCCESS
            school = equipment.read_school(slot)
            assert school.has_school and school.unresolved_candidates == 0, str(item.definition)
            combinations.add((str(slot), str(school.element)))
        assert len(combinations) == 36, len(combinations)
        assert len(inventory.get_snapshot().items) == 36
        assert len(equipment.get_snapshot().items) == 6
        state['combinations'] = sorted(combinations)
        state['inventory_count'] = 36
        state['equipment_count'] = 6
        finish()
    except Exception:
        finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)

