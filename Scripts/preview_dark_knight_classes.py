"""Scope-correct review: existing DarkKnight male, cloak slot and proposed elite scale.
Only writes the isolated review map and its cloak-mask material; no combat migration.
"""
import unreal as u
import time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DarkKnightClassReview'
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
vendor='/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male'
mesh=u.load_asset(vendor+'/Meshes/SKM_DKM_Full_With_Sword')
idle=u.load_asset(vendor+'/Animations/Anim_DKM_Idle')
assert mesh and idle and mesh.skeleton==idle.get_editor_property('skeleton')
slots=[str(x.material_slot_name) for x in mesh.materials]
cloak=next(i for i,s in enumerate(slots) if 'Cloak' in s)
matpath='/Game/Enemies/DarkKnight/Review/M_ReviewHideCloak'
mask=u.load_asset(matpath) if E.does_asset_exist(matpath) else None
if not mask:
    mask=u.AssetToolsHelpers.get_asset_tools().create_asset('M_ReviewHideCloak','/Game/Enemies/DarkKnight/Review',u.Material,u.MaterialFactoryNew())
    mask.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    zero=u.MaterialEditingLibrary.create_material_expression(mask,u.MaterialExpressionConstant,0,0)
    zero.set_editor_property('r',0.)
    u.MaterialEditingLibrary.connect_material_property(zero,'',u.MaterialProperty.MP_OPACITY_MASK)
    u.MaterialEditingLibrary.recompile_material(mask)
    assert E.save_loaded_asset(mask,False)
map_path='/Game/Enemies/DarkKnight/Review/L_DarkKnightClassReview'
assert not E.does_asset_exist(map_path),'Already exists; inspect rather than overwrite'
assert level.new_level(map_path)
world=editor.get_editor_world()
def spawn(cls,pos,rot=u.Rotator()):return actors.spawn_actor_from_class(cls,pos,rot)
floor=spawn(u.StaticMeshActor,u.Vector(0,0,-15))
floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(u.Vector(20,20,.3))
light=spawn(u.DirectionalLight,u.Vector(0,0,500),u.Rotator(pitch=-35,yaw=180,roll=0))
lc=light.get_component_by_class(u.DirectionalLightComponent);lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_intensity(5.)
sky=spawn(u.SkyLight,u.Vector(0,0,300)).get_component_by_class(u.SkyLightComponent)
sky.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sky.set_editor_property('cubemap',u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'))
sky.set_intensity(2.);sky.recapture_sky()
report={'scope':vendor,'map':map_path,'slots':slots,'samples':[]}
for i,(name,scale,show_cloak) in enumerate([('01 NORMAL',1.,False),('02 ELITE',1.2,False),('03 HEAVY',1.,True),('04 HEAVY ELITE',1.2,True)]):
    y=(1.5-i)*260
    a=spawn(u.SkeletalMeshActor,u.Vector(0,y,0),u.Rotator(pitch=0,yaw=-90,roll=0))
    a.set_actor_label(name);a.set_folder_path('DarkKnightOnly')
    a.set_actor_scale3d(u.Vector(scale,scale,scale))
    c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh)
    c.override_animation_data(idle,False,False,.5,0.)
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    if not show_cloak:c.set_material(cloak,mask)
    text=spawn(u.TextRenderActor,u.Vector(70,y,12)).get_component_by_class(u.TextRenderComponent)
    text.set_text(name+'  '+str(scale));text.set_world_size(16.)
    text.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    key=spawn(u.PointLight,u.Vector(300,y,280)).get_component_by_class(u.PointLightComponent)
    key.set_mobility(u.ComponentMobility.MOVABLE);key.set_intensity(2500.);key.set_attenuation_radius(1000.)
    report['samples'].append({'label':name,'mesh':mesh.get_path_name(),'scale':scale,'cloak':show_cloak})
position=u.Vector(1150,0,300);aim=u.Vector(0,0,115)
rotation=u.MathLibrary.find_look_at_rotation(position,aim)
u.EditorLevelLibrary.set_level_viewport_camera_info(position,rotation)
assert level.save_current_level()
capture=actors.spawn_actor_from_class(u.SceneCapture2D,position,rotation,transient=True)
cc=capture.get_component_by_class(u.SceneCaptureComponent2D)
rt=u.RenderingLibrary.create_render_target2d(world,2000,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target',rt);cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('fov_angle',50.)
pp=cc.get_editor_property('post_process_settings')
for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
               override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,
               override_auto_exposure_bias=True,auto_exposure_bias=-4.,override_bloom_intensity=True,bloom_intensity=0.).items():pp.set_editor_property(k,v)
cc.set_editor_property('post_process_settings',pp)
stage=0;stamp=time.monotonic()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    global stage,stamp
    if time.monotonic()-stamp<(18 if stage==0 else 4):return
    try:
        name=['front.png','rear.png','helmet.png'][stage]
        u.RenderingLibrary.export_render_target(world,cc.texture_target,str(out),name)
        stage+=1
        if stage<3:
            if stage==1:
                position=u.Vector(-1150,0,300);aim=u.Vector(0,0,115)
            else:
                cc.set_editor_property('texture_target',u.RenderingLibrary.create_render_target2d(world,1000,1000,u.TextureRenderTargetFormat.RTF_RGBA8))
                position=u.Vector(250,-440,220);aim=u.Vector(0,-390,205)
                cc.set_editor_property('fov_angle',32.)
            capture.set_actor_location(position,False,True)
            capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(position,aim),False)
            cc.capture_scene();stamp=time.monotonic();return
        report['status']='rendered'
    except Exception:report['error']=traceback.format_exc()
    (out/'review.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False)
cb=u.register_slate_post_tick_callback(tick)
