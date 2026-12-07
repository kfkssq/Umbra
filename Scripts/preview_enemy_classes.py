"""Build an isolated equipment review map from installed vendor parts, then render it.

Review mannequins only: no replacement of production Definitions or combat rules.
"""
raise RuntimeError('Rejected preview: unauthorized Undead_Knight substitution. Use preview_dark_knight_classes.py only.')
import unreal as u
import json
import time
import traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'EnemyClassReview'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
path = '/Game/Enemies/Review/L_EnemyClassificationReview'
if u.EditorAssetLibrary.does_asset_exist(path):
    assert level.load_level(path)
    assert not any(a.get_actor_label().startswith('01_Normal') for a in actors.get_all_level_actors()), 'Review already populated'
else:
    assert level.new_level(path)
world = editor.get_editor_world()
parts_root = '/Game/Asset/Undead_Knight/Mesh/Separate/Skeletal_Mesh/SK_Undead_Knight_'
idle = u.load_asset('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle')
report = {'map': path, 'variants': [], 'purpose': 'equipment and scale review, not gameplay migration'}
models = []

def spawn(cls, pos, rot=u.Rotator()):
    return actors.spawn_actor_from_class(cls, pos, rot)

floor = spawn(u.StaticMeshActor, u.Vector(0, 0, -15))
floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(u.Vector(20, 20, .3))
floor.set_actor_label('ReviewFloor')
light = spawn(u.DirectionalLight, u.Vector(0,0,500), u.Rotator(pitch=-45,yaw=-35,roll=0))
light.get_component_by_class(u.DirectionalLightComponent).set_intensity(3.)
sky = spawn(u.SkyLight,u.Vector(0,0,400))
sky.get_component_by_class(u.SkyLightComponent).set_intensity(1.)

base = ['Head', 'Top', 'Hand', 'Leg', 'Boots', 'Cloth', 'Armor']
variants = [
    ('01_Normal', 1., base),
    ('02_Elite', 1.2, base + ['Cloak', 'Fur', 'Acess']),
    ('03_Heavy', 1., base + ['Armor_2', 'Glove']),
    ('04_HeavyElite', 1.2, base + ['Armor_2', 'Glove', 'Helmet', 'Cloak', 'Fur', 'Acess'])
]
for i, (name, scale, parts) in enumerate(variants):
    row = {'name': name, 'scale': scale, 'parts': []}
    for part in parts:
        mesh = u.load_asset(parts_root + part)
        assert mesh, part
        assert mesh.skeleton == idle.get_editor_property('skeleton'), part + ': incompatible idle skeleton'
        a = spawn(u.SkeletalMeshActor, u.Vector(0, (1.5-i)*260, 0), u.Rotator(pitch=0,yaw=-90,roll=0))
        a.set_actor_scale3d(u.Vector(scale,scale,scale))
        a.set_actor_label(name+'_'+part)
        a.set_folder_path('Review/'+name)
        c = a.skeletal_mesh_component
        c.set_skeletal_mesh_asset(mesh)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        c.override_animation_data(idle, False, False, .5, 0.)
        models.append(a)
        row['parts'].append({'mesh':mesh.get_path_name(), 'skeleton':mesh.skeleton.get_path_name()})
    report['variants'].append(row)

pos = u.Vector(1150,0,380)
aim = u.Vector(0,0,110)
rot = u.MathLibrary.find_look_at_rotation(pos,aim)
u.EditorLevelLibrary.set_level_viewport_camera_info(pos,rot)
assert level.save_current_level()
capture = actors.spawn_actor_from_class(u.SceneCapture2D,pos,rot,transient=True)
cc = capture.get_component_by_class(u.SceneCaptureComponent2D)
rt = u.RenderingLibrary.create_render_target2d(world,2000,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target',rt)
cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('fov_angle',50.)
pp = cc.get_editor_property('post_process_settings')
pp.set_editor_property('override_auto_exposure_method',True)
pp.set_editor_property('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property('override_auto_exposure_bias',True)
pp.set_editor_property('override_auto_exposure_apply_physical_camera_exposure',True)
pp.set_editor_property('auto_exposure_apply_physical_camera_exposure',False)
pp.set_editor_property('auto_exposure_bias',0.)
cc.set_editor_property('post_process_settings',pp)
start = time.monotonic()
u.EditorPythonScripting.set_keep_python_script_alive(True)

def tick(dt):
    if time.monotonic()-start < 20:
        return
    try:
        cc.capture_scene()
        u.RenderingLibrary.export_render_target(world,rt,str(out),'lineup.png')
        report['status']='rendered'
    except Exception:
        report['error']=traceback.format_exc()
    (out/'preview.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)

callback = u.register_slate_post_tick_callback(tick)
