"""Native low-resolution render-target bake. No production bindings or maps saved."""
import unreal as u, time, json, traceback
from pathlib import Path
OUT=Path(u.Paths.project_saved_dir()).resolve()/'PoisonBakeReview'; OUT.mkdir(exist_ok=True)
ROOT='/Game/Combat/Elements/Review/Poison/Baked/'
level=u.get_editor_subsystem(u.LevelEditorSubsystem); editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
world=editor.get_editor_world(); actors=u.get_editor_subsystem(u.EditorActorSubsystem)
system=u.load_asset('/Game/Combat/Elements/Review/Poison/NS_PoisonCenterApproved'); assert system
actor=actors.spawn_actor_from_class(u.NiagaraActor,u.Vector(0,0,5000))
fx=actor.get_component_by_class(u.NiagaraComponent); fx.set_asset(system)
for k,v in {'User._height':0.,'User._Size':.45,'User._AllAlpha':.55}.items():fx.set_variable_float(k,v)
fx.activate(True)
actor_name=actor.get_name()
capture_actor=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(400,0,5400),u.Rotator(-45,180,0))
cap=capture_actor.get_component_by_class(u.SceneCaptureComponent2D)
capture_name=capture_actor.get_name()
rt=u.RenderingLibrary.create_render_target2d(world,256,256,u.TextureRenderTargetFormat.RTF_RGBA16F,u.LinearColor(0,0,0,1))
atlas=u.RenderingLibrary.create_render_target2d(world,2048,2048,u.TextureRenderTargetFormat.RTF_RGBA16F,u.LinearColor(0,0,0,1))
cap.set_editor_properties(dict(texture_target=rt,capture_every_frame=False,capture_on_movement=False,
    projection_type=u.CameraProjectionMode.ORTHOGRAPHIC,ortho_width=260.,
    capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,
    primitive_render_mode=u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST))
cap.show_only_actor_components(actor)
flags=[]
for name in ['Atmosphere','Fog','VolumetricFog','SkyLighting']:
    flag=u.EngineShowFlagsSetting();flag.set_editor_properties(dict(show_flag_name=name,enabled=False));flags.append(flag)
cap.set_editor_property('show_flag_settings',flags)
performance_settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=performance_settings.get_editor_property('bThrottleCPUWhenNotForeground')
performance_settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
level.editor_request_begin_play()
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
start=time.monotonic(); last=start; frame=0; pending=False; ready=False
report={'source':system.get_path_name(),'frames':64,'tile':256,'width_cm':260,'angle':45,'parameters':{'height':0,'size':.45,'alpha':.55}}
def finish(error=''):
    if level.is_in_play_in_editor():level.editor_request_end_play()
    performance_settings.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    report['error']=error
    (OUT/'bake.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global frame,last,pending,ready,world,actor,fx,cap,start
    try:
        now=time.monotonic(); assert now-start<180,'bake timeout'
        if not ready:
            if not level.is_in_play_in_editor():return
            world=editor.get_game_world()
            if not world:return
            temporary=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.NiagaraActor) if a.get_name()==actor_name)
            temporary.destroy_actor()
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            u.UmbraSkillEditorLibrary.prepare_skill_test(world)
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False)
                e.set_actor_location(u.Vector(6000,6000,110),False,True)
            player=u.GameplayStatics.get_player_character(world,0)
            if player:player.set_actor_location(u.Vector(3000,0,110),False,True)
            actor=next(e for e in enemies if e.get_class().get_name()=='BP_KnightNormal_C')
            actor.set_actor_location(u.Vector(0,0,110),False,True)
            actor.get_component_by_class(u.CharacterMovementComponent).disable_movement()
            tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Poisoned")))')
            u.AbilitySystemLibrary.add_loose_gameplay_tags(actor,tags)
            fx=next(c for c in actor.get_components_by_class(u.NiagaraComponent) if c.get_asset()==system)
            cap=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.SceneCapture2D) if a.get_name()==capture_name).get_component_by_class(u.SceneCaptureComponent2D)
            cap.get_owner().set_actor_location(u.Vector(400,0,510),False,True)
            cap.get_owner().set_actor_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(400,0,510),u.Vector(0,0,110)),False)
            cap.set_editor_property('texture_target',rt);cap.clear_show_only_components();cap.show_only_component(fx)
            u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cap.get_owner(),0)
            for k,v in {'User._height':0.,'User._Size':.45,'User._AllAlpha':.55}.items():fx.set_variable_float(k,v)
            report['component']=fx.get_path_name()
            ready=True;start=last=now;return
        if now-start<8:return
        if pending:
            canvas,size,ctx=u.RenderingLibrary.begin_draw_canvas_to_render_target(world,atlas)
            canvas.draw_texture(rt,u.Vector2D(frame%8*256,frame//8*256),u.Vector2D(256,256),u.Vector2D(0,0),u.Vector2D(1,1),u.LinearColor(1,1,1,1),u.BlendMode.BLEND_OPAQUE)
            u.RenderingLibrary.end_draw_canvas_to_render_target(world,ctx)
            frame+=1;pending=False
            if frame==64:
                tex=u.RenderingLibrary.render_target_create_static_texture2d_editor_only(atlas,ROOT+'T_PoisonBaked',u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
                assert tex
                # PIE assets cannot be saved. Export lossless EXR and import after PIE.
                export=u.AssetExportTask();export.set_editor_properties(dict(object=tex,filename=str(OUT/'atlas.exr'),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterEXR()))
                u.Exporter.run_asset_export_task(export)
                report['texture']=tex.get_path_name();report['elapsed']=now-start
                finish();return
        if now-last>=.125:
            center=actor.get_actor_location()
            cap.get_owner().set_actor_location(center+u.Vector(400,0,400),False,True)
            cap.get_owner().set_actor_rotation(u.MathLibrary.find_look_at_rotation(center+u.Vector(400,0,400),center),False)
            for child in fx.get_children_components(True):
                if isinstance(child,u.PrimitiveComponent):cap.show_only_component(child)
            cap.capture_scene();pending=True;last=now
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
