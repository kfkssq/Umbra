"""Reload saved workbench; verify automatic RT updates without explicit capture calls."""
import unreal as u
import time, json, traceback
from pathlib import Path
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench')
level.editor_set_viewport_realtime(True)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
rigs = [a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Tune_Rogue_')]
assert len(rigs) == 2
lights = [(l, l.intensity) for a in rigs for l in a.get_components_by_class(u.PointLightComponent)]
light_defaults = [(a.get_actor_label(), l.get_name(), l.intensity) for a in rigs for l in a.get_components_by_class(u.PointLightComponent)]
def update_lights(restore):
    # Editing an SCS component can reconstruct its actor; never reuse component pointers.
    for label, name, intensity in light_defaults:
        actor = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == label)
        light = next(l for l in actor.get_components_by_class(u.PointLightComponent) if l.get_name() == name)
        light.set_editor_property('intensity', intensity if restore else 0.)
targets = [a.get_component_by_class(u.SceneCaptureComponent2D).texture_target for a in rigs]
assert all(a.get_component_by_class(u.SceneCaptureComponent2D).capture_every_frame for a in rigs)
report = {'checks': ['saved map reloaded', 'both capture_every_frame persisted'], 'before': [], 'dark': [], 'restored': []}
start = time.monotonic()
stage = 0
busy = False

def sample():
    result = []
    for rt in targets:
        pixels = u.RenderingLibrary.read_render_target(world, rt, False)
        if isinstance(pixels, tuple): pixels = next(x for x in pixels if not isinstance(x, bool))
        result.append(sum(p.r + p.g + p.b for p in pixels) / len(pixels))
    return result

def tick(dt):
    global start, stage, busy
    level.editor_invalidate_viewports()
    if busy or time.monotonic() - start < 8: return
    busy = True
    done = False
    try:
        if stage == 0:
            report['before'] = sample()
            assert all(x > 1 for x in report['before'])
            report['lights'] = [{'name': l.get_path_name(), 'mobility': str(l.mobility), 'intensity': l.intensity} for l, intensity in lights]
            update_lights(False)
            stage = 1
        elif stage == 1:
            report['dark'] = sample()
            assert all(d < b * .7 for b, d in zip(report['before'], report['dark'])), 'RT did not respond to lights off'
            update_lights(True)
            stage = 2
        else:
            report['restored'] = sample()
            assert all(r > b * .7 for b, r in zip(report['before'], report['restored'])), 'RT did not restore'
            report['checks'].append('both RTs automatically responded to lights off and restored, without CaptureScene')
            report['result'] = 'passed'
            done = True
        start = time.monotonic()
    except Exception:
        report['result'] = 'failed'
        report['error'] = traceback.format_exc()
        done = True
    finally:
        busy = False
        if done:
            update_lights(True)
            out = Path(u.Paths.project_saved_dir()) / 'RogueStudioWorkbench/live-verification.json'
            out.write_text(json.dumps(report, indent=2), encoding='utf8')
            u.unregister_slate_post_tick_callback(handle)
            u.EditorPythonScripting.set_keep_python_script_alive(False)
            u.SystemLibrary.quit_editor()

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
