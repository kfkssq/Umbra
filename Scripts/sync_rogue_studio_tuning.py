"""Publish saved workbench component tuning, excluding all debug capture plumbing."""
import unreal as u
import json, re, shutil, time
from pathlib import Path

project = Path(u.Paths.project_dir()).resolve()
out = project / 'Saved/RogueStudioWorkbench' / ('Sync_' + time.strftime('%Y%m%d_%H%M%S'))
out.mkdir(parents=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert not level.is_in_play_in_editor()
assert level.load_level('/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench')
sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
lib = u.SubobjectDataBlueprintFunctionLibrary
transform = ['relative_location', 'relative_rotation', 'relative_scale3d']
camera = ['fov_angle', 'projection_type', 'ortho_width', 'post_process_settings', 'post_process_blend_weight']
light = ['intensity', 'light_color', 'attenuation_radius', 'intensity_units', 'use_temperature', 'temperature',
         'source_radius', 'soft_source_radius', 'source_length', 'indirect_lighting_intensity',
         'volumetric_scattering_intensity', 'cast_shadows', 'visible', 'lighting_channels',
         'use_inverse_squared_falloff', 'light_falloff_exponent', 'specular_scale', 'diffuse_scale']
mesh_props = ['animation_mode', 'animation_data']
protected = ['texture_target', 'capture_every_frame', 'capture_on_movement', 'primitive_render_mode', 'capture_source', 'show_flag_settings']

def text(v):
    if isinstance(v, u.Object): return v.get_path_name()
    return re.sub(r'0x[0-9A-Fa-f]+', 'ADDRESS', str(v))

def equal(a, b):
    if isinstance(a, u.Rotator) and isinstance(b, u.Rotator):
        return all(abs((getattr(a, k) - getattr(b, k) + 180) % 360 - 180) < .001 for k in ('pitch', 'yaw', 'roll'))
    if isinstance(a, u.Vector) and isinstance(b, u.Vector):
        return all(abs(getattr(a, k) - getattr(b, k)) < .001 for k in ('x', 'y', 'z'))
    return text(a) == text(b)

def templates(bp):
    result = {}
    for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
        obj = lib.get_object_for_blueprint(lib.get_data(handle), bp)
        if isinstance(obj, u.SceneComponent): result[obj.get_name().removesuffix('_GEN_VARIABLE')] = obj
    return result

plans = []
for name in ('Portrait', 'FullBody'):
    bp_path = '/Game/Characters/Rogue/UI/BP_Rogue' + name + 'Studio'
    bp = u.load_asset(bp_path)
    actor = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == 'Tune_Rogue_' + name)
    ts = templates(bp)
    entries = []
    for c in actor.get_components_by_class(u.SceneComponent):
        if not isinstance(c, (u.SceneCaptureComponent2D, u.LightComponent, u.SkeletalMeshComponent)): continue
        assert c.get_name() in ts, 'New component needs explicit authoring: ' + c.get_name()
        props = transform + (camera if isinstance(c, u.SceneCaptureComponent2D) else light if isinstance(c, u.LightComponent) else mesh_props)
        values = {}
        for prop in props:
            try:
                value = c.get_editor_property(prop)
                # get_editor_property returns borrowed struct views. Compilation reconstructs
                # the workbench instances; snapshots must own their data before either BP changes.
                values[prop] = value.copy() if isinstance(value, u.StructBase) else value
            except Exception:
                if prop in transform + ['intensity', 'light_color', 'fov_angle']: raise
        entries.append((c.get_name(), values))
    assert len(entries) >= 4
    capture = next(c for c in ts.values() if isinstance(c, u.SceneCaptureComponent2D))
    guards = {p: text(capture.get_editor_property(p)) for p in protected}
    assert '/Debug/' not in guards['texture_target']
    src = project / ('Content' + bp_path.removeprefix('/Game') + '.uasset')
    shutil.copy2(src, out / src.name)
    plans.append((bp, entries, guards))

report = {'source_map': '/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench', 'backups': str(out), 'studios': []}
for bp, entries, guards in plans:
    ts = templates(bp)
    changes = []
    for name, values in entries:
        for prop, value in values.items():
            before = text(ts[name].get_editor_property(prop))
            after = text(value)
            if before != after:
                ts[name].set_editor_property(prop, value)
                changes.append({'component': name, 'property': prop, 'before': before, 'after': after})
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    ts = templates(bp)
    for name, values in entries:
        for prop, value in values.items():
            actual = ts[name].get_editor_property(prop)
            if not equal(actual, value):
                (out / 'mismatch.json').write_text(json.dumps({'component': name, 'property': prop, 'expected': text(value), 'actual': text(actual)}, indent=2), encoding='utf8')
                raise AssertionError((name, prop, text(value), text(actual)))
    capture = next(c for c in ts.values() if isinstance(c, u.SceneCaptureComponent2D))
    assert guards == {p: text(capture.get_editor_property(p)) for p in protected}, 'Production capture plumbing changed'
    report['studios'].append({'blueprint': bp.get_path_name(), 'changes': changes, 'protected_capture_settings': guards})
report['result'] = 'passed'
(out / 'sync.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
(project / 'Saved/RogueStudioWorkbench/latest-sync.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('ROGUE_TUNING_SYNC_PASSED')
# Real PIE verifies the production widgets rather than only the authoring map.
source = (project / 'Scripts/review_rogue_parity_visuals.py').read_text(encoding='utf8')
source = source.replace("'Sparrow' if '-PreviewSparrow' in u.SystemLibrary.get_command_line() else 'Greystone'", "'Sparrow'")
source = source.replace("'RogueParityRepair/Baseline'", "'RogueStudioWorkbench/SyncPIE'")
exec(compile(source, 'review_rogue_parity_visuals_sync.py', 'exec'), {})
