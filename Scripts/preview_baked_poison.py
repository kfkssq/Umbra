"""Review-only material and nine-enemy A/B; no production Blueprint saves."""
import unreal as u,time,json,traceback,statistics
from pathlib import Path
OUT=Path(u.Paths.project_saved_dir()).resolve()/'PoisonBakeReview';OUT.mkdir(exist_ok=True)
ROOT='/Game/Combat/Elements/Review/Poison/Baked/'
bake_report=json.loads((OUT/'bake.json').read_text(encoding='utf-8'))
assert not bake_report['error']
import_task=u.AssetImportTask()
import_task.set_editor_properties(dict(filename=str(OUT/'atlas.exr'),destination_path=ROOT[:-1],destination_name='T_PoisonBakedCaptured',automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([import_task])
tex=u.load_asset(ROOT+'T_PoisonBakedCaptured');assert tex
export=u.AssetExportTask();export.set_editor_properties(dict(object=tex,filename=str(OUT/'atlas.exr'),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterEXR()))
u.Exporter.run_asset_export_task(export)
tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_HDR)
tex.set_editor_property('srgb',False)
u.EditorAssetLibrary.save_loaded_asset(tex,False)
performance_settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=performance_settings.get_editor_property('bThrottleCPUWhenNotForeground')
performance_settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
asset_tools=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary
mat=u.load_asset(ROOT+'M_PoisonBaked') or asset_tools.create_asset('M_PoisonBaked',ROOT[:-1],u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
mat.set_editor_properties(dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True))
def node(cls,x,y):return M.create_material_expression(mat,cls,x,y)
texture=node(u.MaterialExpressionTextureObject,-800,0);texture.set_editor_property('texture',tex)
uv=node(u.MaterialExpressionTextureCoordinate,-800,200)
clock=node(u.MaterialExpressionTime,-800,400)
phase=node(u.MaterialExpressionScalarParameter,-800,600);phase.set_editor_properties(dict(parameter_name='Phase',default_value=0.))
custom=node(u.MaterialExpressionCustom,-400,0)
inputs=[]
for name in ['Tex','UV','Clock','Phase']:
    inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
custom.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4,code='''
float t=8+fmod(Clock*8+Phase,56);
float f=floor(t), b=min(f+1,63), w=frac(t);
float2 local=clamp(UV,0.5/256.0,255.5/256.0);
float4 a=Texture2DSample(Tex,TexSampler,(float2(fmod(f,8),floor(f/8))+local)/8);
float4 c=Texture2DSample(Tex,TexSampler,(float2(fmod(b,8),floor(b/8))+local)/8);
float4 result=lerp(a,c,w);
if(t>=56){
 float s=t-56, j=floor(s), k=min(j+1,7);
 float4 d=Texture2DSample(Tex,TexSampler,(float2(j,0)+local)/8);
 float4 e=Texture2DSample(Tex,TexSampler,(float2(k,0)+local)/8);
 result=lerp(result,lerp(d,e,frac(s)),smoothstep(56,64,t));
}
float alpha=saturate(1-result.a);
return float4(result.rgb/max(alpha,0.001),alpha);
'''))
for n,name in [(texture,'Tex'),(uv,'UV'),(clock,'Clock'),(phase,'Phase')]:M.connect_material_expressions(n,'',custom,name)
rgb=node(u.MaterialExpressionComponentMask,0,0);rgb.set_editor_properties(dict(r=True,g=True,b=True,a=False))
alpha=node(u.MaterialExpressionComponentMask,0,200);alpha.set_editor_properties(dict(r=False,g=False,b=False,a=True))
M.connect_material_expressions(custom,'',rgb,'');M.connect_material_expressions(custom,'',alpha,'')
M.connect_material_property(rgb,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
M.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat,False)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
camera_position=u.Vector(1100,0,1210)
camera=actors.spawn_actor_from_class(u.CameraActor,camera_position,u.MathLibrary.find_look_at_rotation(camera_position,u.Vector(0,0,110)));camname=camera.get_name()
plane=u.load_asset('/Engine/BasicShapes/Plane'); originals=[];cards=[]
card_names=[]
for i in range(9):
    card=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,110))
    mesh=card.get_component_by_class(u.StaticMeshComponent);mesh.set_mobility(u.ComponentMobility.MOVABLE)
    card_names.append(card.get_name())
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
L=u.UmbraSkillEditorLibrary
tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Poisoned")))')
report={'stages':[],'resolution':'1280x720 requested','note':'PIE, same camera; temporary cards only, status icons remain active'}
began=time.monotonic();state='start';mode=1 if globals().get('BAKED_ONLY',False) else -1;deltas=[];shots=[]
def command(s):u.SystemLibrary.execute_console_command(world,s)
def finish(err=''):
    performance_settings.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
    report['error']=err
    (OUT/('performance_baked_final.json' if globals().get('BAKED_ONLY',False) else 'performance.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def change_mode():
    global mode,stamp,state,deltas
    mode+=1
    if mode==3:finish();return
    for e in enemies:u.AbilitySystemLibrary.remove_loose_gameplay_tags(e,tags)
    for card in cards:card.set_actor_hidden_in_game(True)
    if mode:
        for e in enemies:
            u.AbilitySystemLibrary.add_loose_gameplay_tags(e,tags)
            if mode==2:
                for c in e.get_components_by_class(u.NiagaraComponent):
                    if c.get_asset()==originals[0]:c.destroy_component(e)
        if mode==2:
            for card in cards:card.set_actor_hidden_in_game(False)
    stamp=time.monotonic();state='warm';deltas=[]
    command('t.MaxFPS 30')
def tick(dt):
    global state,world,player,enemies,stamp,deltas
    try:
        assert time.monotonic()-began<240,'review timeout'
        if state=='start':level.editor_request_begin_play();state='wait';return
        if state=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            L.prepare_skill_test(world)
            all_enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in all_enemies:
                e.set_editor_property('ai_behavior_enabled',False)
                e.set_actor_location(u.Vector(6000,6000,110),False,True)
            knights=[e for e in all_enemies if e.get_class().get_name()=='BP_KnightNormal_C']
            skeletons=[e for e in all_enemies if e.get_class().get_name()=='BP_SkeletonNormal_C']
            enemies=knights[:5]+skeletons[:4];assert len(enemies)==9,len(enemies)
            for i,e in enumerate(enemies):
                pos=u.Vector((i//3-1)*240,(i%3-1)*240,110);e.set_actor_location(pos,False,True)
                s=e.get_editor_property('statuses');originals.append(s.get_editor_property('poisoned_effect'))
                card=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_name()==card_names[i])
                card.set_actor_location(pos,False,True)
                mesh=card.get_component_by_class(u.StaticMeshComponent);mesh.set_static_mesh(plane)
                mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);mesh.set_cast_shadow(False)
                card.set_actor_rotation(u.MathLibrary.make_rot_from_z(u.Vector(1,0,1)),False);card.set_actor_scale3d(u.Vector(2.6,2.6,2.6))
                mid=mesh.create_dynamic_material_instance(0,mat);mid.set_scalar_parameter_value('Phase',i*6.7)
                card.set_actor_hidden_in_game(True);cards.append(card)
            player.set_actor_location(u.Vector(2000,0,110),False,True)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
            u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
            viewport=u.WidgetLayoutLibrary.get_viewport_size(world)
            report['viewport_size']=[viewport.x,viewport.y]
            report['texture']=tex.get_path_name()
            command('r.VSync 0');command('r.GPUCsvStatsEnabled 1');command('r.DynamicRes.OperationMode 0');command('r.ScreenPercentage 100')
            change_mode();return
        if state=='warm' and time.monotonic()-stamp>10:
            active_fluids=sum(1 for e in enemies for c in e.get_components_by_class(u.NiagaraComponent) if c.get_asset()==originals[0])
            assert active_fluids==(9 if mode==1 else 0),str(active_fluids)
            report.setdefault('counts',[]).append(dict(mode=mode,fluid_components=active_fluids,cards=9 if mode==2 else 0))
            command('t.MaxFPS 0');command('csvprofile start');stamp=time.monotonic();state='sample';return
        if state=='sample':
            deltas.append(dt)
            if time.monotonic()-stamp<10:return
            command('csvprofile stop');command('t.MaxFPS 30')
            ordered=sorted(deltas)
            report['stages'].append(dict(mode=['none','original9','baked9'][mode],frames=len(deltas),median_frame_ms=statistics.median(deltas)*1000,p95_frame_ms=ordered[int(.95*(len(ordered)-1))]*1000))
            if mode:
                path=OUT/(['none','original9','baked9'][mode]+'.png')
                command('HighResShot 1280x720 filename="'+path.as_posix()+'"');shots.append(str(path))
            stamp=time.monotonic();state='settle';return
        if state=='settle' and time.monotonic()-stamp>3:change_mode()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)

