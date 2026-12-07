"""Rendered slot 5 lifecycle and cancellation smoke test; no asset saves."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkyRecovery';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
data=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');state=dict(stage='start',cases=[]);began=time.monotonic();world=player=target=camera=None;start=None;then=0;cd=0;case=None
impact_class=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy').generated_class()
lava_burst=u.load_asset('/Game/Asset/Barbar/Particles/Impacts/PS_Impact_ExplosionHeavy_LavaPuddle')
cases=[('complete',0),('cancel_point',.7),('cancel_dissolve',1.5),('cancel_hidden',2.2),('cancel_fall',2.65)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def tick(dt):
 global world,player,target,camera,start,then,cd,case
 try:
  assert time.monotonic()-began<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   assert data.recovery_ascend_niagara.get_name()=='NS_Teleport_Start_10' and data.strike_visual_class==impact_class and not data.strike_niagara and not data.strike_effect,'wrong preparation/landing effects'
   assert data.recovery_teleport_materials and data.recovery_teleport_materials[0].get_name()=='M_RecoveryFireDissolve','missing adapted dissolve material'
   assert data.recovery_teleport_color.r==155 and data.recovery_teleport_color.g==0,'wrong Overview fire color'
   camera=player.get_component_by_class(u.CameraComponent);start=player.get_actor_location()
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   # Let the previous impact cue finish before attributing audio to a new cast.
   if lib.count_skill_test_sound(player,data.resolve_voice)>0 or u.GameplayStatics.get_all_actors_of_class(world,impact_class):return
   name,cancel=cases.pop(0);player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   for key,value in [('Health',40.),('HealthRegen',0.),('Resource',0.)]:lib.set_skill_test_attribute(player,key,value)
   case=dict(name=name,cancel_at=cancel,hidden=False,pillar=False,above_camera=False,voice=False,landed=False,apex=0.,camera_z=camera.get_world_location().z,materials=[x.get_path_name() for x in player.mesh.get_materials()],teleport_material=False,end_fx=False)
   case['bounds_scale']=player.mesh.get_editor_property('bounds_scale')
   case['cast_shadow']=player.mesh.get_editor_property('cast_shadow')
   state['cases'].append(case);assert lib.inject_skill_test_input(player,4),'slot 5 input';then=u.GameplayStatics.get_time_seconds(world);state['stage']='run';return
  if state['stage']=='run':
   t=u.GameplayStatics.get_time_seconds(world)-then;pos=player.get_actor_location();height=pos.z-start.z
   hidden=player.mesh.get_editor_property('hidden_in_game');hp=lib.read_test_attribute(player,'Health');enemy=lib.read_test_attribute(target,'Health')
   voice=lib.count_skill_test_sound(player,data.resolve_voice)>0;pillar=bool(data.recovery_ascend_niagara) and lib.count_skill_test_niagara(player,data.recovery_ascend_niagara)>0
   assert lib.count_skill_test_sound(player,data.resolve_voice)<=1,'roar played twice'
   case['apex']=max(case['apex'],height)
   actors=u.GameplayStatics.get_all_actors_of_class(world,impact_class);end_fx=bool(actors)
   if lib.count_skill_test_niagara(player,lava_burst)>0:
    assert case['landed'],'lava burst before landing'
    if not case.get('lava_burst'):case['lava_burst_time']=t
    if t-case['lava_burst_time']>.25 and not case.get('lava_burst_shot'):shot('skill5-lava-burst');case['lava_burst_shot']=True
    case['lava_burst']=True
   changed=[x.get_path_name() for x in player.mesh.get_materials()]!=case['materials']
   if changed:
    assert not player.mesh.get_editor_property('cast_shadow'),'displaced mesh casts stretched shadows'
    case['teleport_material']=True
    assert t>=data.recovery_material_start_time-.04,'skin replaced before transition'
    mid=player.mesh.get_material(0)
    c=mid.get_vector_parameter_value('Color');assert c.r==155 and c.g==0 and c.b==0,'dissolve color lost'
    noise=mid.get_scalar_parameter_value('strength_VN');case['max_noise']=max(case.get('max_noise',0),noise)
   if t<.85:assert not changed,'white/demo skin during normal windup'
   if hidden:case['hidden']=True
   if pillar:case['pillar']=True
   if height>100:
    assert abs(camera.get_world_location().z-case['camera_z'])<5,'camera follows airborne character'
    assert 'IGNORE' in str(player.get_component_by_class(u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)).upper(),'pawn collision in air'
   if pos.z>camera.get_world_location().z+100:case['above_camera']=True
   if hp>40:
    assert height<12,'heal before landing';case['landed']=True
   if voice and not case['voice']:
    assert abs(height)<12 and not hidden and .75<t<1.2,'voice must start during takeoff preparation';case['voice']=True;case['voice_height']=height;case['voice_time']=t
   if end_fx:
    assert case['landed'],'LavaImpactHeavy before landing';case['end_fx']=True
    assert len(actors)==1,'duplicate LavaImpactHeavy'
    fx=actors[0];ground=player.get_actor_location()-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
    assert (fx.get_actor_location()-ground).length()<12,'LavaImpactHeavy not at ground contact'
    assert not fx.get_actor_enable_collision(),'cosmetic collision enabled'
   if not case['landed']:assert enemy==10000,'damage before landing'
   if case['name']=='complete':
    for key,condition in [('point',.5<t<.8),('dissolve',1.25<t<1.6),('scatter',1.8<t<2.03),('hidden',hidden and t>2.15),('descent',height>50 and height<300),('impact',case['landed'] and t>3.5)]:
     if condition and not case.get('shot_'+key):shot('skill5-'+key);case['shot_'+key]=True
   elif t>=case['cancel_at'] and not case.get('cancelled'):
    lib.interrupt_skill_test(player,False);case['cancelled']=True
   if t<5.5:return
   if case['name']=='complete' and t<12:return
   if case['name']=='complete':assert not actors,'LavaImpactHeavy not cleaned up'
   assert not hidden and not pillar,'presentation not restored'
   assert [x.get_path_name() for x in player.mesh.get_materials()]==case['materials'],'materials not restored'
   assert player.mesh.get_editor_property('bounds_scale')==case['bounds_scale'],'mesh bounds not restored'
   assert player.mesh.get_editor_property('cast_shadow')==case['cast_shadow'],'mesh shadows not restored'
   assert abs(height)<12 and abs(camera.get_world_location().z-case['camera_z'])<5,'position or camera not restored'
   assert 'BLOCK' in str(player.get_component_by_class(u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)).upper(),'collision not restored'
   assert lib.read_test_attribute(player,'Resource')==0,'resource cost'
   if case['name']=='complete':assert all(case.get(k) for k in ['hidden','pillar','above_camera','voice','landed','end_fx','lava_burst','teleport_material']) and case.get('max_noise',0)>1500 and enemy<10000,'missing complete stage'
   else:
    assert hp==40 and enemy==10000 and not end_fx and not voice,'cancel produced impact or left audio playing'
    if case['name']=='cancel_point':assert not case['voice'],'voice before preparation'
   case['result']='passed';state['stage']='next'
 except Exception as ex:u.log_error('SKY_RECOVERY_FAILED '+repr(ex));finish(repr(ex))
cb=u.register_slate_post_tick_callback(tick)
