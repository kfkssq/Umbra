"""Render the saved review scene with consistent front and detail cameras."""
raise RuntimeError('Rejected preview: unauthorized Undead_Knight substitution. Use preview_dark_knight_classes.py only.')
import unreal as u
import time
import json
import traceback
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve() / 'EnemyClassReview'
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Enemies/Review/L_EnemyClassificationReview')
world = editor.get_editor_world()
idle=u.load_asset('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle')
# Armor includes torso geometry: it is mandatory even for the lighter silhouette.
for i,name in enumerate(['01_Normal','02_Elite']):
    label=name+'_Armor'
    if not any(a.get_actor_label()==label for a in actors.get_all_level_actors()):
        a=actors.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector())
        a.set_actor_label(label);a.set_folder_path('Review/'+name)
        a.skeletal_mesh_component.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/Undead_Knight/Mesh/Separate/Skeletal_Mesh/SK_Undead_Knight_Armor'))
        scale=1. if i==0 else 1.2
        a.set_actor_scale3d(u.Vector(scale,scale,scale))
for a in actors.get_all_level_actors():
    if isinstance(a,u.DirectionalLight):
        a.set_actor_rotation(u.Rotator(pitch=-35,yaw=180,roll=0),False)
        a.get_component_by_class(u.DirectionalLightComponent).set_mobility(u.ComponentMobility.MOVABLE)
        a.get_component_by_class(u.DirectionalLightComponent).set_intensity(5.)
    if isinstance(a,u.SkeletalMeshActor):
        a.set_actor_rotation(u.Rotator(pitch=0,yaw=-90,roll=0),False)
        index=int(a.get_actor_label()[:2])-1
        a.set_actor_location(u.Vector(0,(1.5-index)*260,0),False,True)
        a.skeletal_mesh_component.override_animation_data(u.load_asset('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle'),False,False,.5,0.)
    if isinstance(a,u.SkyLight):
        s=a.get_component_by_class(u.SkyLightComponent)
        s.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        s.set_editor_property('cubemap',u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'))
        s.set_intensity(2.);s.recapture_sky()
for i in range(4):
    label='ReviewKey_'+str(i)
    matches=[a for a in actors.get_all_level_actors() if a.get_actor_label()==label]
    key=matches[0] if matches else actors.spawn_actor_from_class(u.PointLight,u.Vector(300,(1.5-i)*260,280))
    key.set_actor_label(label)
    lc=key.get_component_by_class(u.PointLightComponent)
    lc.set_mobility(u.ComponentMobility.MOVABLE)
    lc.set_intensity(2500.);lc.set_attenuation_radius(1000.)
for i,text in enumerate(['01  NORMAL  1.00','02  ELITE  1.20','03  HEAVY  1.00','04  HEAVY ELITE  1.20']):
    label='ReviewLabel_'+str(i)
    matches=[a for a in actors.get_all_level_actors() if a.get_actor_label()==label]
    a=matches[0] if matches else actors.spawn_actor_from_class(u.TextRenderActor,u.Vector(40,(1.5-i)*260,15))
    a.set_actor_label(label)
    c=a.get_component_by_class(u.TextRenderComponent)
    c.set_text(text);c.set_world_size(16.)
    c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
assert level.save_current_level()
pos = u.Vector(1150,0,300)
rot = u.MathLibrary.find_look_at_rotation(pos,u.Vector(0,0,115))
capture = actors.spawn_actor_from_class(u.SceneCapture2D,pos,rot,transient=True)
cc = capture.get_component_by_class(u.SceneCaptureComponent2D)
rt = u.RenderingLibrary.create_render_target2d(world,2000,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target',rt)
cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('fov_angle',50.)
pp=cc.get_editor_property('post_process_settings')
pp.set_editor_property('override_auto_exposure_method',True)
pp.set_editor_property('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property('override_auto_exposure_bias',True)
pp.set_editor_property('override_auto_exposure_apply_physical_camera_exposure',True)
pp.set_editor_property('auto_exposure_apply_physical_camera_exposure',False)
exposures=[0,-1,-2,-3,-4,-5,-6]
pp.set_editor_property('auto_exposure_bias',exposures[0])
cc.set_editor_property('post_process_settings',pp)
start=time.monotonic(); stage=0; stamp=start
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    global stage,stamp
    if time.monotonic()-stamp < (15 if stage==0 else 2): return
    try:
        filename='review_ev'+str(exposures[stage])+'.png' if stage<len(exposures) else ['heavy_elite_front.png','heavy_elite_back.png'][stage-len(exposures)]
        u.RenderingLibrary.export_render_target(world,cc.texture_target,str(out),filename)
        stage+=1
        if stage<len(exposures):
            pp.set_editor_property('auto_exposure_bias',exposures[stage]);cc.set_editor_property('post_process_settings',pp)
            cc.capture_scene();stamp=time.monotonic();return
        if stage<len(exposures)+2:
            close_rt=u.RenderingLibrary.create_render_target2d(world,1000,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
            cc.set_editor_property('texture_target',close_rt)
            pp.set_editor_property('auto_exposure_bias',-4.);cc.set_editor_property('post_process_settings',pp)
            aim=u.Vector(0,-390,120)
            position=aim+u.Vector(440 if stage==len(exposures) else -440,-150,30)
            capture.set_actor_location(position,False,True)
            capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(position,aim),False)
            cc.set_editor_property('fov_angle',38.)
            cc.capture_scene();stamp=time.monotonic();return
    except Exception:
        (out/'capture-error.txt').write_text(traceback.format_exc())
    u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    import runpy
    runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/smoke_passive_prototype_enemies.py'))
cb=u.register_slate_post_tick_callback(tick)
