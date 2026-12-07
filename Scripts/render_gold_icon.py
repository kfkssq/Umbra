"""Render selected high-detail gold pile in UE with true alpha; no background-removal inference."""
import unreal as u
import time,json,traceback,runpy
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/GoldCurrency'
runpy.run_path(str(root/'Scripts/import_tevy_gold.py'))
report=json.loads((out/'import.json').read_text(encoding='utf8'))
world=u.EditorLoadingAndSavingUtils.new_blank_map(False)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
prop=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
prop.static_mesh_component.set_static_mesh(u.load_asset(report['meshes'][0]))
center,extent=prop.get_actor_bounds(False)
key=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,300),u.Rotator(-45,-35,0))
key.light_component.set_intensity(5)
fill=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(),u.Rotator(-25,135,0))
fill.light_component.set_intensity(2)
sky=actors.spawn_actor_from_class(u.SkyLight,u.Vector())
sky.light_component.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sky.light_component.set_editor_property('cubemap',u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'))
sky.light_component.set_mobility(u.ComponentMobility.MOVABLE)
sky.light_component.set_intensity(2);sky.light_component.recapture_sky()
capture=actors.spawn_actor_from_class(u.SceneCapture2D,center+u.Vector(100,-150,150))
capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(capture.get_actor_location(),center),False)
comp=capture.capture_component2d
comp.set_editor_properties(dict(capture_every_frame=False,capture_on_movement=False,
    projection_type=u.CameraProjectionMode.ORTHOGRAPHIC,ortho_width=max(extent.x,extent.y)*2.35))
color=u.RenderingLibrary.create_render_target2d(world,512,512,u.TextureRenderTargetFormat.RTF_RGBA8)
mask=u.RenderingLibrary.create_render_target2d(world,512,512,u.TextureRenderTargetFormat.RTF_RGBA16F)
pp=comp.get_editor_property('post_process_settings')
pp.set_editor_properties(dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
    override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,
    override_auto_exposure_bias=True,auto_exposure_bias=1,override_bloom_intensity=True,bloom_intensity=0))
comp.set_editor_properties(dict(post_process_settings=pp,post_process_blend_weight=1))
u.EditorPythonScripting.set_keep_python_script_alive(True)
began=time.monotonic();state={'phase':0}
def tick(dt):
    try:
        if time.monotonic()-began<12:return
        if state['phase']==0:
            comp.set_editor_properties(dict(texture_target=color,capture_source=u.SceneCaptureSource.SCS_BASE_COLOR))
            comp.capture_scene();state['phase']=1;return
        if state['phase']==1:
            comp.set_editor_properties(dict(texture_target=mask,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR))
            comp.capture_scene();state['phase']=2;return
        if state['phase']==2:
            source=root/'SourceAssets/TevyGoldCoinPile/T_GoldPile.png'
            assert u.UmbraGoldEditorLibrary.export_icon(color,mask,str(source))
            task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path='/Game/Items/Currency',
                destination_name='T_GoldPile',automated=True,replace_existing=True,save=True))
            u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            icon=u.load_asset('/Game/Items/Currency/T_GoldPile');assert icon
            icon.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
                lod_group=u.TextureGroup.TEXTUREGROUP_UI,srgb=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS))
            u.EditorAssetLibrary.save_loaded_asset(icon,False)
            item=u.load_asset('/Game/Items/Currency/DA_Gold');item.set_editor_property('icon',icon)
            u.EditorAssetLibrary.save_loaded_asset(item,False)
            (out/'icon.json').write_text(json.dumps(dict(result='passed',icon=icon.get_path_name(),source=str(source))),encoding='utf8')
            state['phase']=3;return
        comp.set_editor_property('texture_target',None)
        u.unregister_slate_post_tick_callback(callback)
        u.EditorPythonScripting.set_keep_python_script_alive(False)
        u.SystemLibrary.quit_editor()
    except Exception:
        (out/'icon.json').write_text(json.dumps(dict(result='failed',error=traceback.format_exc())),encoding='utf8')
        u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
callback=u.register_slate_post_tick_callback(tick)

