"""Capture ownership and brush/animation regression through the real character switch."""
import unreal as u
import time, json, traceback, re
from pathlib import Path
out = Path(u.Paths.project_saved_dir()) / 'PortraitSwitchRegression'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
stage = 0
start = stamp = time.monotonic()
busy = False
report = {'samples': []}
audit = '-PortraitAudit' in u.SystemLibrary.get_command_line()

def sample(label):
    world = editor.get_game_world()
    pc = u.GameplayStatics.get_player_controller(world, 0)
    data = {'label': label, 'pawn': u.GameplayStatics.get_player_pawn(world, 0).get_class().get_name(), 'captures': [], 'portraits': []}
    report['samples'].append(data)
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        for c in actor.get_components_by_class(u.SceneCaptureComponent2D):
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            data['captures'].append({'actor': actor.get_path_name(), 'class': actor.get_class().get_name(), 'target': c.texture_target.get_path_name() if c.texture_target else None,
                'head': re.sub(r'0x[0-9a-fA-F]+', 'ADDRESS', str(mesh.get_socket_transform('head', u.RelativeTransformSpace.RTS_COMPONENT))) if mesh else None})
    for w in u.WidgetLibrary.get_all_widgets_of_class(world, u.UmbraPortrait, False):
        widget = None
        for candidate in u.ObjectIterator(u.Image):
            if candidate.get_name() != str(w.get_editor_property('portrait_image_name')): continue
            owner = candidate.get_outer()
            while owner:
                if owner == w:
                    widget = candidate
                    break
                owner = owner.get_outer()
            if widget: break
        if not isinstance(widget, u.Image): continue
        resource = widget.brush.resource_object
        data['portraits'].append({'widget': w.get_path_name(), 'visible': w.is_visible(), 'resource': resource.get_path_name() if resource else None,
            'dynamic': isinstance(resource, u.MaterialInstanceDynamic), 'material': isinstance(resource, u.MaterialInterface)})
    return data

def finish(error=''):
    report.update(result='failed' if error else 'passed', error=error)
    (out / ('audit.json' if audit else 'result.json')).write_text(json.dumps(report, indent=2), encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global stage, stamp, busy
    if busy: return
    busy = True
    try:
        assert time.monotonic()-start < 150, 'timeout'
        if stage == 0:
            level.editor_request_begin_play(); stage = 1; return
        if not level.is_in_play_in_editor() or time.monotonic()-start < 18: return
        if time.monotonic()-stamp < 3: return
        world = editor.get_game_world()
        pc = u.GameplayStatics.get_player_controller(world, 0)
        if stage == 1:
            pc.show_combat_hud(); sample('greystone_start')
            assert pc.switch_to_next_character(), 'switch to Rogue failed'
        elif stage == 2:
            sample('rogue_after_switch')
            pc.toggle_character_menu()
        elif stage == 3:
            sample('rogue_equipment')
            u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename="' + (out/'rogue-equipment.png').resolve().as_posix() + '" -nosuffix')
        elif stage == 4:
            sample('rogue_later')
            pc.toggle_character_menu()
            assert pc.switch_to_next_character(), 'switch back failed'
        elif stage == 5:
            sample('greystone_return')
            assert pc.switch_to_next_character(), 'repeat Rogue failed'
        elif stage == 6:
            sample('rogue_return')
            if not audit:
                for s in report['samples'][1:]:
                    visible = [p for p in s['portraits'] if p['visible']]
                    assert visible and all(p['material'] for p in visible), 'static fallback: '+s['label']
                    if 'Sparrow' in s['pawn']:
                        assert all(p['dynamic'] for p in visible), 'Rogue MID missing: '+s['label']
                    targets = [c['target'] for c in s['captures'] if c['target']]
                    assert len(targets) == len(set(targets)), 'shared capture target: '+s['label']
                a, b = report['samples'][2:4]
                for c in a['captures']:
                    if 'Rogue' not in c['class'] or not c['head']: continue
                    match = next(x for x in b['captures'] if x['actor']==c['actor'])
                    assert c['head'] != match['head'], 'idle frozen: '+c['actor']
            finish(); return
        stage += 1; stamp=time.monotonic()
    except Exception: finish(traceback.format_exc())
    finally: busy=False

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
