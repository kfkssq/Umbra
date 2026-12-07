"""Photograph project-owned character models into static UI textures using UE scene capture.
Temporary actors are removed; the production map is never saved.
"""
import unreal as u
import time, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueReview/Portrait'
out.mkdir(parents=True,exist_ok=True)
icons=out.parent/'Icons';icons.mkdir(exist_ok=True)
for p in u.EditorAssetLibrary.list_assets('/Game/Asset/Icons/flat_skills_icons_no_color/rogue_assassin',True,False):
 a=u.load_asset(p)
 if isinstance(a,u.Texture2D):
  t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(icons/(a.get_name()+'.png')),automated=True,prompt=False,exporter=u.TextureExporterPNG()));u.Exporter.run_asset_export_task(t)
for p in ['/Game/UI/HeroPortrait/WBP_HeroPortrait','/Game/UI/HUD/WBP_PlayerHUDGroup']:
 a=u.load_asset(p)
 if a:
  (out/(a.get_name()+'.txt')).write_text(u.UmbraSkillEditorLibrary.describe_widget(a),encoding='utf8')
  (out/(a.get_name()+'-images.json')).write_text(json.dumps([{ 'name':w.get_name(),'brush':w.brush.export_text()} for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(a) if isinstance(w,u.Image)],ensure_ascii=False,indent=2),encoding='utf8')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
temporary=[]
def spawn(cls, location, rotation=u.Rotator()):
    a=actors.spawn_actor_from_class(cls,location,rotation,transient=True)
    temporary.append(a)
    return a

origin=u.Vector(0,0,-20000)
model=spawn(u.SkeletalMeshActor,origin,u.Rotator(pitch=0,yaw=-90,roll=0))
mesh=model.skeletal_mesh_component
capture=spawn(u.SceneCapture2D,origin)
cc=capture.get_component_by_class(u.SceneCaptureComponent2D)
target=u.RenderingLibrary.create_render_target2d(world,512,600,u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target',target)
cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('primitive_render_mode',u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
cc.show_only_actor_components(model)
cc.set_editor_property('capture_every_frame',True)
cc.set_editor_property('fov_angle',30)
pp=cc.get_editor_property('post_process_settings')
pp.set_editor_property('override_auto_exposure_method',True)
pp.set_editor_property('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property('override_auto_exposure_bias',True)
pp.set_editor_property('auto_exposure_bias',1.0)
cc.set_editor_property('post_process_settings',pp)
for location,intensity,color in [(u.Vector(180,-100,-19780),18000,u.LinearColor(1,.88,.73,1)),(u.Vector(60,150,-19800),12000,u.LinearColor(.65,.78,1,1))]:
    light=spawn(u.PointLight,location)
    light.point_light_component.set_intensity(intensity)
    light.point_light_component.set_light_color(color)
    light.point_light_component.set_attenuation_radius(1000)

entries=[('Sparrow','/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow')]
index=0
busy=False
stamp=time.monotonic()
report=[]
def setup():
    name,path=entries[index]
    mesh.set_skeletal_mesh_asset(u.load_asset(path))
    head=mesh.get_socket_location('head')
    aim=head
    position=aim+u.Vector(100,7,3)
    capture.set_actor_location(position,False,False)
    capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(position,aim),False)
    u.log('PORTRAIT_HEAD '+name+' '+str(head))
setup()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    global index,stamp,busy
    if busy or time.monotonic()-stamp<12:return
    busy=True
    try:
        name,path=entries[index]
        cc.capture_scene()
        assetpath='/Game/Characters/Rogue/UI/T_'+name+'Dialogue'
        u.RenderingLibrary.export_render_target(world,target,str(out),name+'.png')
        task=u.AssetImportTask()
        task.set_editor_property('filename',str(out/(name+'.png')))
        task.set_editor_property('destination_path','/Game/Characters/Rogue/UI')
        task.set_editor_property('destination_name','T_'+name+'Dialogue')
        task.set_editor_property('automated',True)
        task.set_editor_property('replace_existing',True)
        task.set_editor_property('save',False)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        texture=u.load_asset(assetpath)
        assert texture
        texture.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
        texture.set_editor_property('compression_no_alpha',True)
        texture.set_editor_property('srgb',True)
        texture.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        assert u.EditorAssetLibrary.save_loaded_asset(texture,False)
        report.append(dict(asset=texture.get_path_name(),model=path))
        index+=1
        if index<len(entries):setup();stamp=time.monotonic();busy=False;return
        bp=u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState');u.get_default_object(bp.generated_class()).set_editor_property('character_portrait',texture);u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
        (out/'assets.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        import runpy
        runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/finalize_sparrow_ui.py'))
    except Exception as e:
        (out/'error.txt').write_text(repr(e),encoding='utf8');u.log_error(repr(e))
    for actor in reversed(temporary):actors.destroy_actor(actor)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)

