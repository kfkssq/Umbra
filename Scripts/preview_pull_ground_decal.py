"""One temporary inward ground-decal preview on real skill5; no production binding."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PullGroundDecalReview';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
path='/Game/Skills/Greystone/Review/Pull/M_InwardGroundReview'
mat=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/TargetingPrototype/M_TargetCircle',path)
assert mat;M.delete_all_material_expressions(mat)
mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=u.BlendMode.BLEND_TRANSLUCENT))
uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-600,0)
custom=M.create_material_expression(mat,u.MaterialExpressionCustom,0,0)
inputs=[]
for name in ['UV','Age','Strength']:
 i=u.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
custom.set_editor_properties(dict(inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,code='''
float2 p=(UV-.5)*2; float r=length(p); float a=atan2(p.y,p.x);
float edge=smoothstep(.14,.26,r)*(1-smoothstep(.88,.99,r));
// Positive time in radial phase transports the visible crests toward smaller radius.
float phase=frac(r*3.0+Age*.90+.11*sin(a*3.0));
float w=abs(phase-.5); float aa=max(fwidth(phase),.004);
float windStripe=1-smoothstep(.018,.055+aa,w);
float arcs=smoothstep(.15,.72,sin(a*5.0+r*4.5+Age*.22));
float wisps=.65+.35*sin(a*17.0+r*32.0-Age*.6);
return saturate(windStripe*arcs*wisps*edge*Strength*.72);
'''))
M.connect_material_expressions(uv,'',custom,'UV')
for idx,name in enumerate(['Age','Strength']):
 node=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-600,180+idx*130);node.set_editor_properties(dict(parameter_name=name,default_value=0. if name=='Age' else 1.));M.connect_material_expressions(node,'',custom,name)
color=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,0,300);color.set_editor_properties(dict(parameter_name='Tint',default_value=u.LinearColor(.82,.78,.70,1)))
M.connect_material_property(custom,'',u.MaterialProperty.MP_OPACITY);M.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
origin=u.Vector(-2000,-2000,0);camera_pos=origin+u.Vector(1000,-1350,1550)
cam=actors.spawn_actor_from_class(u.CameraActor,camera_pos,u.MathLibrary.find_look_at_rotation(camera_pos,origin+u.Vector(0,0,40)));cam.set_actor_label('GroundPullReviewCamera');cam.get_component_by_class(u.CameraComponent).set_field_of_view(52.)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');duration=d.recovery_vanish_time/d.play_rate
began=time.monotonic();stage='start';captured=False;decal=None;mid=None;cooldown=None;cycle=0;report={'material':path,'production_binding':False,'radius':d.recovery_pull_radius,'duration':duration,'screenshots':0,'cycles':[]}
def now():return u.GameplayStatics.get_time_seconds(world)
def save(): (out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def finish(err=''):
 global stage,decal
 report['error']=err;save()
 if decal:decal.destroy_component(decal);decal=None
 if cooldown is not None:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cooldown))
 settings.set_editor_property('bThrottleCPUWhenNotForeground',old);u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 stage='finished';u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
def setup():
 global stamp,stage,row
 L.prepare_skill_test(world);player.set_actor_location(origin+u.Vector(0,0,110),False,True)
 assert L.configure_element_school_test(player,4,-1)
 for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):e.set_actor_location(origin+u.Vector(5000,5000,100),False,True)
 for i,e in enumerate(targets):
  e.set_actor_tick_enabled(True);e.set_editor_property('ai_behavior_enabled',False);e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
  for k,v in [('Health',10000.),('HealthRegen',0.),('MaxToughness',100.),('Toughness',0.)]:assert L.set_skill_test_attribute(e,k,v)
  e.set_actor_location(origin+u.Vector(350 if i==0 else -530,-120+i*240,110),False,True)
  for w in e.get_components_by_class(u.WidgetComponent):w.set_visibility(False)
 row={'index':cycle,'cancelled':False};stamp=now();stage='settle'
def tick(dt):
 global world,player,targets,pc,cam,aim,stamp,stage,decal,mid,cooldown,captured,cycle,cast
 try:
  if time.monotonic()-began>300:finish();return
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   cooldown=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   targets=[next(e for e in enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C']]
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
    if a not in targets and a!=player:
     for mesh in a.get_components_by_class(u.SkeletalMeshComponent):mesh.set_visibility(False,True)
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='GroundPullReviewCamera')
   pc=u.GameplayStatics.get_player_controller(world,0);aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
   u.WidgetLayoutLibrary.remove_all_widgets(world);setup();return
  if not level.is_in_play_in_editor():finish();return
  pc.set_view_target_with_blend(cam,0)
  if stage=='settle' and now()-stamp>1:
   assert L.inject_skill_test_input(player,4)
   decal=u.GameplayStatics.spawn_decal_at_location(world,mat,u.Vector(16,d.recovery_pull_radius,d.recovery_pull_radius),origin+u.Vector(0,0,4),u.Rotator(pitch=-90,yaw=0,roll=0),0)
   assert decal;decal.set_fade_screen_size(0);mid=decal.create_dynamic_material_instance();assert mid
   cast=now();stage='cast';return
  if stage=='cast':
   t=now()-cast;end=duration if cycle%2==0 else .8
   if cycle%2==1 and t>=.8 and not row['cancelled']:L.interrupt_skill_test(player,False);row['cancelled']=True
   if decal:
    mid.set_scalar_parameter_value('Age',t);mid.set_scalar_parameter_value('Strength',min(1.,t/.12)*max(0.,min(1.,1-(t-end)/.2)))
    if t>=end+.2:decal.destroy_component(decal);decal=None;row['decal_removed']=t
   if not captured and t>.75:
    u.SystemLibrary.execute_console_command(world,'HighResShot 1920x1080 filename="'+(out/'preview.png').as_posix()+'"');captured=True;report['screenshots']=1;save()
   if aim.is_targeting() and not row.get('confirmed'):
    aim.set_component_tick_enabled(False);assert aim.update_target_location(origin)
    key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);L.inject_target_pointer(player,key,False);row['confirmed']=True
   if t>(14 if cycle%2==0 else 3):
    assert decal is None
    aim.set_component_tick_enabled(True);report['cycles'].append(row);report['cycles']=report['cycles'][-4:];save();cycle+=1;setup()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)

