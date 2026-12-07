"""Render source animations with transient actors; never save a map or asset.

Run in a fresh UE editor with -ExecutePythonScript. Outputs go to Saved/RogueReview.
Frames sample the original timeline at 20 fps, without root compensation or notifies.
"""
import json
import math
import runpy
import time
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()).resolve() / 'RogueReview' / 'Final'
out.mkdir(parents=True, exist_ok=True)
report = {'status': 'starting', 'clips': [], 'errors': [], 'fps': 20,
          'asset_writes': False, 'root_compensation': False,
          'note': 'Source animation sampling; no gameplay, projectile or skill effects.'}
(out / 'api.txt').write_text(str(u.SkeletalMeshComponent.set_position.__doc__) + '\n' +
                            str(u.SkeletalMeshComponent.set_update_animation_in_editor.__doc__), encoding='utf8')
inventory = runpy.run_path(str(Path(u.Paths.project_dir()) / 'Scripts/audit_rogue_animations.py'))
inventory['audit_animations']('/Game/ParagonSparrow')
try:
    performance_class = u.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings')
    u.get_default_object(performance_class).set_editor_property('bThrottleCPUWhenNotForeground', False)
except Exception as error:
    u.log_warning('Optional background throttling setting: ' + str(error))
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
# A fresh unsaved map prevents preview actors from dirtying a gameplay map.
world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
temporary = []

def spawn(cls, location, rotation=u.Rotator()):
    actor = actors.spawn_actor_from_class(cls, location, rotation, transient=True)
    temporary.append(actor)
    return actor

origin = u.Vector(0, 0, -20000)
model = spawn(u.SkeletalMeshActor, origin, u.Rotator(pitch=0, yaw=-90, roll=0))
mesh = model.skeletal_mesh_component
source_mesh = u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow')
assert source_mesh
mesh.set_skeletal_mesh_asset(source_mesh)
mesh.set_update_animation_in_editor(True)
mesh.set_editor_property('visibility_based_anim_tick_option', u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
capture = spawn(u.SceneCapture2D, origin + u.Vector(420, -310, 170))
aim = origin + u.Vector(0, 0, 95)
capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(capture.get_actor_location(), aim), False)
cc = capture.get_component_by_class(u.SceneCaptureComponent2D)
target = u.RenderingLibrary.create_render_target2d(world, 720, 720, u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target', target)
cc.set_editor_property('capture_source', u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('primitive_render_mode', u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
cc.show_only_actor_components(model)
cc.set_editor_property('capture_every_frame', False)
cc.set_editor_property('fov_angle', 36.)
pp = cc.get_editor_property('post_process_settings')
pp.set_editor_property('override_auto_exposure_method', True)
pp.set_editor_property('auto_exposure_method', u.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property('override_auto_exposure_bias', True)
pp.set_editor_property('auto_exposure_bias', -3.)
pp.set_editor_property('override_motion_blur_amount', True)
pp.set_editor_property('motion_blur_amount', 0.)
cc.set_editor_property('post_process_settings', pp)
for offset, intensity, color in [(u.Vector(180,-220,280),1500,u.LinearColor(1,.90,.78,1)),
                                (u.Vector(-120,170,180),1000,u.LinearColor(.65,.80,1,1))]:
    light = spawn(u.PointLight, origin + offset)
    light.point_light_component.set_intensity(intensity)
    light.point_light_component.set_light_color(color)
    light.point_light_component.set_attenuation_radius(1200)

groups = {
    '01_primary': ['Primary_Fire_Slow', 'Primary_Fire_Med', 'Primary_Fire_Fast'],
    '02_movement': ['idle', 'Jog_Fwd_Start', 'Jog_Fwd', 'Jog_Fwd_Stop', 'Jog_Bwd',
                    'Jog_Left', 'Jog_Right', 'Sprint_Fwd', 'Sprint_Bwd',
                    'Turn_Left_90', 'Turn_Right_90', 'Jog_Fwd_Pivot180'],
    '03_skills': ['RMB_Drawback', 'RMB_Loop', 'RMB_Fire', 'Q_Ability_Targeting',
                  'Q_Ability', 'R_Ability_Slow_Fire', 'R_Ability_Med_Fire',
                  'R_Ability_Fast_Fire', 'Cast', 'Bound'],
}
clips = [(group, name) for group, names in groups.items() for name in names]
index = frame = 0
phase = 'load'
stamp = began = time.monotonic()
busy = False
animation = None

def write_report():
    (out / 'render.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')

def finish(error=''):
    if error:
        report['errors'].append(error)
    report['status'] = 'failed' if error else 'rendered'
    write_report()
    for actor in reversed(temporary):
        actors.destroy_actor(actor)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    # Avoid opening AnimationEditor during a Slate callback (UE5.8 crash observed).
    u.SystemLibrary.quit_editor()

def tick(dt):
    global index, frame, phase, stamp, busy, animation
    if busy:
        return
    busy = True
    try:
        if time.monotonic() - began > 1200:
            raise RuntimeError('Preview timed out in ' + phase)
        if phase == 'load':
            if index == len(clips):
                finish()
                return
            group, name = clips[index]
            animation = u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/' + name)
            assert isinstance(animation, u.AnimSequence), name
            assert animation.get_editor_property('skeleton') == source_mesh.skeleton, name
            additive = str(animation.get_editor_property('additive_anim_type'))
            if animation.get_editor_property('additive_anim_type') != u.AdditiveAnimationType.AAT_NONE:
                report['clips'].append({'group': group, 'name': name, 'additive': additive,
                                        'status': 'requires_base_pose_not_rendered'})
                index += 1
                write_report()
                return
            length = animation.get_play_length()
            preview_length = min(length, 3.) if name == 'idle' else length
            directory = out / 'frames' / name
            directory.mkdir(parents=True, exist_ok=True)
            report['clips'].append({'group': group, 'name': name, 'path': animation.get_path_name(),
                                    'seconds': length, 'preview_seconds': preview_length,
                                    'frames': max(2, math.ceil(preview_length * 20 - .0001)),
                                    'additive': additive, 'status': 'rendering'})
            mesh.play_animation(animation, False)
            mesh.set_play_rate(0.)
            frame = 0
            phase = 'pose'
            stamp = time.monotonic()
            write_report()
        elif phase == 'pose' and time.monotonic() - stamp > (10 if index == 0 and frame == 0 else .04):
            row = report['clips'][-1]
            # Editor worlds do not reliably tick transient single-node components.
            # OverrideAnimationData explicitly ticks and refreshes bone transforms.
            sample_time = min(frame / 20., row['seconds'])
            mesh.set_position(sample_time, False)
            mesh.override_animation_data(animation, False, False, sample_time, 0.)
            row.setdefault('hand_samples', []).append(str(mesh.get_socket_location('hand_r')))
            phase = 'capture'
            stamp = time.monotonic()
        elif phase == 'capture' and time.monotonic() - stamp > .04:
            cc.capture_scene()
            phase = 'export'
            stamp = time.monotonic()
        elif phase == 'export' and time.monotonic() - stamp > .04:
            row = report['clips'][-1]
            u.RenderingLibrary.export_render_target(world, target, str(out / 'frames' / row['name']), f'{frame:04d}.png')
            frame += 1
            if frame >= row['frames']:
                row['status'] = 'rendered'
                index += 1
                phase = 'load'
                write_report()
            else:
                phase = 'pose'
            stamp = time.monotonic()
    except Exception as error:
        u.log_error('SPARROW_REVIEW_FAILED ' + repr(error))
        finish(repr(error))
    finally:
        busy = False

report['status'] = 'rendering'
write_report()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
