"""Rendered PIE: production enemy, unified damage settlement, both live UI surfaces and recovery."""
import unreal as u
import time, json, traceback
from pathlib import Path

L = u.UmbraSkillEditorLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
out = Path(u.Paths.project_saved_dir()).resolve() / 'EnemyIronUI'
out.mkdir(exist_ok=True)
state = {'stage': 'start', 'checks': []}
began = stamp = time.monotonic()
old_cooldowns = u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
world = player = enemy = panel = head = None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def stage(name):
    global stamp
    state['stage'] = name
    stamp = time.monotonic()

def check(value, label):
    assert value, label
    state['checks'].append(label)

def bar(widget, name):
    result = L.find_presentation_widget(widget, name)
    assert result, name
    if isinstance(result, u.ProgressBar):return result.get_editor_property('percent')
    # Hero health is deliberately restored to the original pack widget.
    assert result.get_class().get_name() == 'W_ProgressBar_Red_C'
    return result.get_editor_property('DynamicMaterial').get_scalar_parameter_value('Value')

def both(physical, magical):
    for widget in [head, panel]:
        health_name = 'W_ProgressBar_Red' if widget == head else 'W_ProgressBar_Parent'
        expected_health = L.read_test_attribute(enemy, 'Health') / L.read_test_attribute(enemy, 'MaxHealth')
        check(abs(bar(widget, health_name) - expected_health) < .001, 'health follows GAS')
        actual_physical = bar(widget, 'PhysicalResilienceBar')
        actual_magical = bar(widget, 'MagicalToleranceBar')
        check(abs(actual_physical - physical) < .01, f'{widget.get_name()} physical: {actual_physical} expected {physical}')
        check(abs(actual_magical - magical) < .01, f'{widget.get_name()} magical: {actual_magical} expected {magical}')

def shot(name):
    u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out / (name + '.png')).as_posix() + '" -nosuffix')

def finish(error=''):
    state.update(result='failed' if error else 'passed', error=error)
    (out / 'pie.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    u.log('ENEMY_DEFENSES_PIE_' + state['result'].upper())
    if level.is_in_play_in_editor():
        u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns ' + str(old_cooldowns))
        level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world, player, enemy, panel, head
    try:
        assert time.monotonic() - began < 140, state
        elapsed = time.monotonic() - stamp
        current = state['stage']
        if current == 'start':
            level.editor_request_begin_play(); stage('wait'); return
        if current == 'wait' and elapsed > 30 and level.is_in_play_in_editor():
            world = editor.get_game_world()
            u.SystemLibrary.execute_console_command(world, 'ShowFlag.HUD 1')
            player = u.GameplayStatics.get_player_character(world, 0)
            if not player: return
            enemy = L.prepare_skill_test(world)
            assert enemy
            for name in ['DodgeChance', 'BlockChance', 'HealthRegen']:
                assert L.set_skill_test_attribute(enemy, name, 0)
            assert L.read_test_attribute(enemy, 'Shield') == 0
            controller = enemy.get_controller()
            if controller: controller.set_actor_tick_enabled(False)
            head = enemy.get_component_by_class(u.UmbraEnemyHealthBarComponent).get_user_widget_object()
            stage('hover'); return
        if enemy:
            L.inject_lab_ground_click(player, enemy.get_actor_location(), False)
        if current == 'hover' and elapsed > 12:
            panels = u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraEnemyTargetPanel, False)
            assert panels
            panel = panels[0]
            both(1, 1)
            for widget in [head, panel]:
                frame = L.find_presentation_widget(widget, 'EnemyVitalsFrame')
                brush = frame.get_editor_property('background')
                check(brush.outline_settings.width > 0, 'iron outline visible')
                check(brush.tint_color.specified_color.a == 0, 'frame interior transparent')
                check(not L.find_presentation_widget(widget, 'PhysicalResilienceLabel'), 'no physical counter')
                check(not L.find_presentation_widget(widget, 'MagicalToleranceLabel'), 'no magic counter')
                check(not L.find_presentation_widget(widget, 'DefenseSideBySide'), 'no obsolete side-by-side row')
                for name in ['PhysicalResilienceBar', 'MagicalToleranceBar']:
                    control = L.find_presentation_widget(widget, name)
                    style = control.get_editor_property('widget_style')
                    check(isinstance(style.fill_image.resource_object, u.Texture2D), 'static texture fill')
                    check(style.background_image.draw_as == u.SlateBrushDrawType.NO_DRAW_TYPE, 'no background')
                    padding = control.get_parent().slot.get_editor_property('padding')
                    check(padding.left == padding.top == padding.right == padding.bottom == 0, 'zero strip spacing')
                if widget == head:
                    check(L.find_presentation_widget(widget, 'HealthStripSize').get_editor_property('height_override') == 6, 'health 6 units high')
                    check(L.find_presentation_widget(widget, 'PhysicalStripSize').get_editor_property('height_override') == 2, 'physical 2 units high')
                    check(L.find_presentation_widget(widget, 'MagicalStripSize').get_editor_property('height_override') == 2, 'magic 2 units high')
            shot('full')
            stage('full_capture'); return
        if current == 'full_capture' and elapsed > 1:
            assert L.apply_defense_test_hit(player, enemy, False)
            both(.75, 1)
            assert L.apply_defense_test_hit(player, enemy, True)
            both(.5, .75)
            stage('partial'); return
        if current == 'partial' and elapsed > .5:
            shot('partial')
            stage('partial_capture'); return
        if current == 'partial_capture' and elapsed > 1:
            for _ in range(2):
                assert L.apply_defense_test_hit(player, enemy, False)
            for _ in range(3):
                assert L.apply_defense_test_hit(player, enemy, True)
            both(0, 0); stage('broken'); return
        if current == 'broken' and elapsed > .5:
            both(0, 0)
            check(enemy.get_editor_property('defenses').get_editor_property('physical_phase') == u.UmbraDefensePhase.BROKEN, 'broken phase')
            shot('broken'); stage('recover'); return
        if current == 'recover' and elapsed > 3:
            physical = bar(panel, 'PhysicalResilienceBar')
            magical = bar(panel, 'MagicalToleranceBar')
            check(0 < magical < physical < 1, 'independent recovery windows')
            assert L.apply_defense_test_hit(player, enemy, False)
            check(abs(bar(panel, 'PhysicalResilienceBar') - physical) < .001, 'recovery ignores hit')
            check(enemy.get_editor_property('defenses').get_editor_property('magical_phase') == u.UmbraDefensePhase.RECOVERING, 'recovery phase')
            shot('recovering'); stage('full'); return
        if current == 'full' and elapsed > 6:
            both(1, 1)
            widgets = u.WidgetLibrary.get_all_widgets_of_class(world, u.UserWidget, False)
            for cls in ['WBP_PlayerHealthBar_C', 'WBP_PlayerResourceBar_C', 'WBP_PlayerExperienceBar_C']:
                instance = next(w for w in widgets if w.get_class().get_name() == cls)
                control = L.find_presentation_widget(instance, 'W_ProgressBar_Red')
                if cls in ['WBP_PlayerHealthBar_C', 'WBP_PlayerResourceBar_C']:
                    check(control.get_class().get_name() == 'W_ProgressBar_Red_C', 'hero original pack widget restored')
                    expected_material = 'Mat_GUI_ProgressBar_Yellow' if cls == 'WBP_PlayerHealthBar_C' else 'Mat_GUI_ProgressBar_Red'
                    check(control.get_editor_property('ProgressBarMaterial').get_name() == expected_material, cls + ' original material restored')
                else:
                    check(isinstance(control, u.ProgressBar), cls + ' static progress')
                    check(isinstance(control.get_editor_property('widget_style').fill_image.resource_object, u.Texture2D), cls + ' texture fill')
            progression = player.player_state.get_progression_component()
            check(progression.grant_experience(145), 'grant test XP')
            stage('experience'); return
        if current == 'experience' and elapsed > 1:
            widgets = u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraProgressionBar, False)
            xp = next(w for w in widgets if w.get_class().get_name() == 'WBP_PlayerExperienceBar_C')
            progression = player.player_state.get_progression_component()
            required = progression.get_required_experience()
            expected = progression.get_editor_property('experience') / required if required else 1
            actual = bar(xp, 'W_ProgressBar_Red')
            state['experience'] = dict(actual=actual, expected=expected)
            check(abs(actual - expected) < .001, 'XP fill follows current growth table')
            assert L.set_skill_test_attribute(player, 'HealthRegen', 0)
            assert L.set_skill_test_attribute(player, 'Health', 60)
            assert L.set_skill_test_attribute(player, 'Resource', 50)
            stage('player_values'); return
        if current == 'player_values' and elapsed > .5:
            widgets = u.WidgetLibrary.get_all_widgets_of_class(world, u.UserWidget, False)
            for cls, attribute in [('WBP_PlayerHealthBar_C','Health'), ('WBP_PlayerResourceBar_C','Resource')]:
                instance = next(w for w in widgets if w.get_class().get_name() == cls)
                maximum = player.player_state.get_attribute_set().get_editor_property('Max' + attribute).get_editor_property('current_value')
                expected = L.read_test_attribute(player, attribute) / maximum
                check(abs(bar(instance, 'W_ProgressBar_Red') - expected) < .001, attribute + ' responds to GAS change')
            u.SystemLibrary.execute_console_command(world, 'umbra.Skills.IgnoreCooldowns 0')
            check(L.inject_skill_test_input(player, 1), 'activate skill for cooldown check')
            stage('cooldown'); return
        if current == 'cooldown' and elapsed > 1:
            slots = u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraSkillSlotWidget, False)
            slot = next(w for w in slots if w.get_editor_property('slot_index') == 1)
            view = slot.read_view_state()
            check(view.cooldown_remaining > 0, 'actual skill cooldown active')
            control = L.find_presentation_widget(slot, 'Pb_Cooldown')
            check(abs(control.get_editor_property('percent') - view.cooldown_fraction) < .03, 'cooldown percent follows GAS')
            check(control.get_visibility() == u.SlateVisibility.HIT_TEST_INVISIBLE, 'static cooldown visible')
            old = L.find_presentation_widget(slot, 'Img_Cooldown')
            check(old.get_visibility() == u.SlateVisibility.COLLAPSED and old.get_editor_property('brush').resource_object is None, 'no cooldown material')
            shot('cooldown'); stage('finish_capture'); return
        if current == 'finish_capture' and elapsed > 1:
            finish()
    except Exception:
        finish(traceback.format_exc())

callback = u.register_slate_post_tick_callback(tick)

