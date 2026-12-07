"""PIE smoke for actual menu integration and standalone presentation widgets. No map writes."""
import unreal as u
import time
import json
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'ServiceUI'
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
state = {'stage': 'start', 'checks': []}
start = stamp = time.monotonic()
world = pc = menu = equipment = view = None

def shot(name):
    u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / (name + '.png')).as_posix() + '" -nosuffix')

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf8')
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0], previous[1], bool(previous[2]))
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(delta):
    global stamp, world, pc, menu, equipment, view
    try:
        assert time.monotonic() - start < 100, 'Timeout: ' + state['stage']
        stage = state['stage']
        if stage == 'start':
            level.editor_request_begin_play(); state['stage'] = 'prepare'; return
        if stage == 'prepare' and level.is_in_play_in_editor() and time.monotonic() - start > 12:
            world = editor.get_game_world()
            pc = u.GameplayStatics.get_player_controller(world, 0)
            pc.toggle_character_menu()
            menu = next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player() == pc)
            equipment = next(w for w in u.ObjectIterator(u.UmbraEquipmentMenu) if w.get_owning_player() == pc)
            menu.show_character_page()
            assert equipment.is_page_active()
            stamp = time.monotonic(); state['stage'] = 'character'; return
        if time.monotonic() - stamp < 2: return
        if stage == 'character':
            shot('pie-character')
            stamp = time.monotonic(); state['stage'] = 'character-shot'; return
        if stage == 'character-shot':
            menu.show_skills_page(); stamp = time.monotonic(); state['stage'] = 'skills'; return
        if stage == 'skills':
            assert not equipment.is_page_active(), 'Hidden equipment preview still active'
            assert lib.find_presentation_widget(menu, 'MainPageSwitcher').get_active_widget_index() == 1
            assert lib.find_presentation_widget(menu, 'SkillTreeView.BranchPlaceholderCanvas')
            assert not lib.find_presentation_widget(menu, 'SkillTreeView.LearnSkillButton').get_is_enabled()
            shot('pie-skills')
            state['checks'].append('Integrated skill tree renders; no skill learning; hidden equipment inactive')
            stamp = time.monotonic(); state['stage'] = 'skills-shot'; return
        if stage == 'skills-shot':
            menu.show_character_page(); stamp = time.monotonic(); state['stage'] = 'return'; return
        if stage == 'return':
            assert equipment.is_page_active(), 'Character page did not recover'
            pc.toggle_character_menu()
            assert not equipment.is_page_active()
            state['checks'].append('Character equipment resumes and suspends on close')
            view = lib.show_service_screen(pc, u.load_asset('/Game/UI/Shop/WBP_Shop'))
            assert view
            stamp = time.monotonic(); state['stage'] = 'shop'; return
        if stage == 'shop':
            assert lib.find_presentation_widget(view, 'PlayerInventory')
            assert lib.find_presentation_widget(view, 'MerchantInventory')
            assert not lib.find_presentation_widget(view, 'ConfirmTradeButton').get_is_enabled()
            shot('pie-shop')
            stamp = time.monotonic(); state['stage'] = 'shop-shot'; return
        if stage == 'shop-shot':
            view.remove_from_parent()
            view = lib.show_service_screen(pc, u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade'))
            state['checks'].append('Shop constructs; both inventory grids and disabled transaction action present')
            stamp = time.monotonic(); state['stage'] = 'forge'; return
        if stage == 'forge':
            assert lib.find_presentation_widget(view, 'UpgradeWeaponSlot')
            assert not lib.find_presentation_widget(view, 'UpgradeButton').get_is_enabled()
            shot('pie-forge')
            state['checks'].append('Forge constructs; weapon slot and disabled upgrade action present')
            stamp = time.monotonic(); state['stage'] = 'stop'; return
        if stage == 'stop':
            view.remove_from_parent(); level.editor_request_end_play(); state['stage'] = 'end'; return
        if stage == 'end' and not level.is_in_play_in_editor(): finish()
    except Exception as e:
        u.log_error('SERVICE_UI_PIE: ' + repr(e)); finish(repr(e))

handle = u.register_slate_post_tick_callback(tick)
