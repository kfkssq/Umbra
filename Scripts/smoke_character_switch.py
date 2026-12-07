"""Rendered standalone PIE; session-only fixtures, no asset saves."""
import unreal as u
import json
import time
import traceback
from pathlib import Path

greystone_start = '-SwitchGreystone' in u.SystemLibrary.get_command_line()
no_capture = '-SwitchNoCapture' in u.SystemLibrary.get_command_line()
out = Path(u.Paths.project_saved_dir()) / 'CharacterSwitchReview' / ('logic' if no_capture else 'greystone' if greystone_start else 'sparrow')
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Maps/L_Prototype' if greystone_start else '/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
started = time.monotonic()
stage = 'start'
stamp = started
report = {'checks': []}
states = {}
snapshots = {}
cycle = 0
skill_index = 0
skill_health = 0.


def check(condition, label):
    assert condition, label
    report['checks'].append(label)


def snapshot(ps):
    return {
        'inventory': sorted(i.instance_id.to_string() for i in ps.get_inventory_component().get_snapshot().items),
        'equipment': sorted(i.instance_id.to_string() for i in ps.get_equipment_component().get_snapshot().items),
        'level': ps.get_progression_component().level,
        'xp': ps.get_progression_component().experience,
        'charges': ps.survival_component.potion_charges,
    }


def belongs_to(widget, roots):
    outer = widget.get_outer()
    while outer:
        if outer in roots:
            return True
        outer = outer.get_outer()
    return False


def finish(error=''):
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()


def tick(delta):
    global stage, stamp, world, pc, player, target, target_hp, cycle, old_location, skill_index, skill_health
    try:
        assert time.monotonic() - started < 200, 'timeout: ' + stage
        if stage == 'start':
            level.editor_request_begin_play()
            stage = 'wait'
            return
        if stage == 'wait':
            if not level.is_in_play_in_editor() or time.monotonic() - started < 12:
                return
            world = editor.get_game_world()
            pc = u.GameplayStatics.get_player_controller(world, 0)
            player = u.GameplayStatics.get_player_character(world, 0)
            check(len(pc.playable_characters) == 2, 'configured two-character roster')
            check(str(pc.switch_character_key.get_editor_property('key_name'))=='Q','runtime switch key is Q')
            for path in ['/Game/Input/IMC_Default','/Game/Input/IMC_MouseLook','/Game/Input/IMC_AttributeDebug']:
                mapping=u.load_asset(path)
                check(not any(str(m.key.get_editor_property('key_name'))=='Q' for m in mapping.get_editor_property('default_key_mappings').get_editor_property('mappings')),path+' has no conflicting Q action')
            old_key=u.Key();old_key.set_editor_property('key_name','F6')
            lib.inject_target_pointer(player,old_key,True);lib.inject_target_pointer(player,old_key,False)
            check(u.GameplayStatics.get_player_character(world,0)==player,'F6 no longer switches characters')
            target = lib.prepare_skill_test(world)
            check(bool(target), 'persistent scene enemy fixture')
            target.set_actor_location(player.get_actor_location() + u.Vector(0, 550, 0), False, True)
            for name in ['DodgeChance', 'BlockChance', 'Shield', 'Toughness']:
                lib.set_skill_test_attribute(target, name, 0.)
            target_hp = lib.read_test_attribute(target, 'Health')
            stage = 'prepare'
        if stage == 'prepare':
            ps = player.player_state
            name = player.get_class().get_name()
            states[name] = ps
            progression = ps.get_progression_component()
            progression.grant_experience(progression.get_required_experience() + (13 if 'Sparrow' in name else 27))
            if 'Sparrow' in name:
                bow = next(i for i in ps.get_inventory_component().get_snapshot().items if str(i.definition.definition_id) == 'Rogue.StarterBow')
                check(ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND, bow.instance_id) == u.UmbraTransferResult.SUCCESS, 'equip Sparrow bow')
            lib.set_skill_test_attribute(player, 'HealthRegen', 0.)
            lib.set_skill_test_attribute(player, 'Health', 123.)
            snapshots[name] = snapshot(ps)
            if not pc.is_character_menu_open(): pc.toggle_character_menu()
            check(pc.is_character_menu_open(), name + ' menu opens')
            stage = 'switch'
            stamp = time.monotonic()
            return
        if stage == 'switch':
            if time.monotonic() - stamp < 1.:
                return
            old_location = player.get_actor_location()
            previous_menu=next(m for m in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False) if m.is_in_viewport() and m.is_visible())
            if cycle%2: previous_menu.show_skills_page()
            else: previous_menu.show_character_page()
            if cycle == 1:
                key = u.Key()
                key.set_editor_property('key_name', 'Q')
                old_player = player
                check(lib.inject_target_pointer(player, key, True), 'Q handled by real Controller InputKey')
                check(u.GameplayStatics.get_player_character(world, 0) != old_player, 'Q switches the actual pawn')
                lib.inject_target_pointer(u.GameplayStatics.get_player_character(world, 0), key, False)
            else:
                check(pc.switch_to_next_character(), 'switch ' + str(cycle))
            player = u.GameplayStatics.get_player_character(world, 0)
            check(pc.is_character_menu_open(), 'switch preserves open character menu')
            active_menus=[m for m in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False) if m.is_in_viewport() and m.is_visible()]
            check(len(active_menus)==1,'exactly one visible rebuilt menu')
            check(active_menus[0].get_owning_player_pawn()==player,'menu owner matches selected character')
            check(active_menus[0]!=previous_menu and not previous_menu.is_in_viewport(),'old menu removed and data bindings recreated')
            check(lib.find_presentation_widget(active_menus[0],'MainPageSwitcher').get_active_widget_index()==cycle%2,'selected character or skills page preserved')
            check((player.get_actor_location() - old_location).length() < 5., 'keeps scene location')
            check(u.GameplayStatics.get_player_controller(world, 0) == pc, 'controller retained')
            check(lib.read_test_attribute(target, 'Health') == target_hp, 'enemy unchanged by switch')
            name = player.get_class().get_name()
            if name not in states:
                stage = 'prepare'
                return
            check(player.player_state == states[name], 'original PlayerState restored ' + name)
            actual = snapshot(player.player_state)
            report['last_snapshot'] = {'before': snapshots[name], 'after': actual}
            check(actual == snapshots[name], 'inventory equipment XP charges retained ' + name)
            check(abs(lib.read_test_attribute(player, 'Health') - 123.) < .1, 'health not reset by switching')
            check(len(u.GameplayStatics.get_all_actors_of_class(world, u.UmbraPlayerCharacter)) == 1, 'only one live playable pawn')
            cycle += 1
            stamp = time.monotonic()
            if cycle < 6:
                return
            menus = [m for m in u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraCharacterMenu, False) if m.is_in_viewport()]
            check(bool(menus), 'new character menu created')
            menus[0].show_skills_page()
            stage = 'ui'
            return
        if stage == 'ui':
            if time.monotonic() - stamp < 2.:
                return
            menus = [m for m in u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraCharacterMenu, False) if m.is_in_viewport()]
            views = [v for v in u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraSkillTreeView, False) if belongs_to(v, menus)]
            count = 0
            for node in u.ObjectIterator(u.UmbraSkillTreeNode):
                outer = node.get_outer()
                while outer:
                    if outer in views:
                        check(node.definition == player.player_state.initial_skill_slots[node.skill_index].definition, 'skill tree binds current character slot')
                        count += 1
                        break
                    outer = outer.get_outer()
            check(count > 0, 'skill tree nodes checked')
            if not no_capture:
                check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(player, str((out / 'switched-character.png').resolve())), 'capture switched character')
                u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / 'switched-menu.png').resolve().as_posix() + '" -nosuffix')
            stage = 'combat_start'
            stamp = time.monotonic()
            return
        if stage == 'combat_start':
            if time.monotonic() - stamp < 1.:
                return
            pc.toggle_character_menu()
            target.set_actor_location(player.get_actor_location() + u.Vector(0, 140, 0), False, True)
            player.set_actor_rotation(u.Rotator(0, 90, 0), False)
            check(lib.start_audio_test_attack(player, target), 'basic attack works after repeated switching')
            check(not pc.switch_to_next_character(), 'switch blocked during active attack')
            stage = 'attack'
            stamp = time.monotonic()
            return
        if stage == 'attack':
            if time.monotonic() - stamp < 2.:
                return
            check(lib.read_test_attribute(target, 'Health') < target_hp, 'post-switch attack deals settled damage')
            lib.interrupt_skill_test(player, False)
            stage = 'skill_start' if 'Sparrow' in player.get_class().get_name() else 'death'
        if stage == 'skill_start':
            skill_health = lib.read_test_attribute(target, 'Health')
            check(lib.activate_sparrow_test_skill(player, skill_index, target.get_actor_location() - u.Vector(0, 0, 90)), 'post-switch Sparrow skill activates ' + str(skill_index))
            stage = 'skill_wait'
            stamp = time.monotonic()
            return
        if stage == 'skill_wait':
            if time.monotonic() - stamp < 3.:
                return
            check(lib.read_test_attribute(target, 'Health') < skill_health, 'post-switch Sparrow skill damages ' + str(skill_index))
            lib.interrupt_skill_test(player, False)
            skill_index += 1
            stage = 'skill_start' if skill_index < 3 else 'death'
            return
        if stage == 'death':
            check(not pc.is_character_menu_open(),'menu can close normally after repeated switches')
            check(pc.switch_to_next_character(),'switch while menu closed')
            check(not pc.is_character_menu_open(),'closed menu stays closed after switching')
            player=u.GameplayStatics.get_player_character(world,0)
            lib.set_skill_test_attribute(player, 'Health', 0.)
            pc.toggle_character_menu()
            rejected_menu=next(m for m in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False) if m.is_in_viewport() and m.is_visible())
            check(not pc.switch_to_next_character(), 'dead character cannot switch')
            check(pc.is_character_menu_open() and rejected_menu.is_in_viewport() and rejected_menu.is_visible(),'rejected switch preserves existing open menu')
            finish()
    except Exception:
        finish(traceback.format_exc())


u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
