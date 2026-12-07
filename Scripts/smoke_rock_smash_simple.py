"""RockSmash radial regression plus top-down overlay at 0.35/1.2/2.5s. Debug decals/camera only in PIE; no saves."""
import unreal as u,time,json,traceback,math,os
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RockSmashSimple';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
test_wall=None
overlay_material=None
overlay_decal=None
state={'stage':'start','checks':[],'cases':[]};began=time.monotonic();stamp=0;world=player=target=aim=None;start=None;cd=0;case=None
D=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');BP=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash')
R=float(D.radius)
cases=[('crater_center',0,0,True,0),('leap_near',0,0,True,0),('leap_far',0,0,True,0),('gap',230,0,False,0),('crack',0,-280,True,0),('ring',450,0,True,0),('overlap',0,-380,True,0),('outside',610,0,False,0),('rotated_crack',0,-280,True,90),('cancel',0,0,False,0),('recovery_cancel',450,0,True,0),('leave_ring',450,0,False,0),('enter_ring',230,0,True,0)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,label):
 assert ok,label
 state['checks'].append(label)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(name):
 global stamp
 state['stage']=name;stamp=now()
def mouse(name):
 k=u.Key();k.import_text(name);check(lib.inject_target_pointer(player,k,True),'pointer '+name);lib.inject_target_pointer(player,k,False)
def vec(v):return [v.x,v.y,v.z]
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,aim,start,case,cd,overlay_material,overlay_decal,test_wall
 try:
  assert time.monotonic()-began<240,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   arm=player.get_component_by_class(u.SpringArmComponent)
   if arm:arm.target_arm_length=2200;arm.set_relative_rotation(u.Rotator(pitch=-90,yaw=0,roll=0),False,True)
   u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   check(D.leap_rock_smash and not D.leap_ground_crack and D.resource_cost==0,'saved radial and zero cost');stage('next');return
  if state['stage']=='next':
   if test_wall:test_wall.destroy_actor();test_wall=None
   if overlay_decal:overlay_decal.set_decal_material(None);overlay_decal.set_visibility(False);overlay_decal=None
   if not cases:
    finish();return
   for actor in u.GameplayStatics.get_all_actors_of_class(world,BP.generated_class()):actor.destroy_actor()
   player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world);target.get_component_by_class(u.CapsuleComponent).set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_IGNORE);player.set_actor_rotation(u.Rotator(0,0,0),True);lib.set_skill_test_attribute(player,'Resource',0.)
   for component in target.get_components_by_class(u.SceneComponent):component.set_visibility(False,True)
   name,x,y,hit,yaw=cases.pop(0);rad=math.radians(yaw);f=u.Vector(math.cos(rad),math.sin(rad),0);r=u.Vector(-f.y,f.x,0)
   case=dict(peak=0,samples=[],name=name,expected_hit=hit,forward=vec(f),right=vec(r),local_target=[x,y],fx_seen=False);state['cases'].append(case)
   distance=100 if name=='leap_near' else (900 if name=='leap_far' else (0 if name=='leap_zero' else 350));case['request']=vec(start+f*distance+u.Vector(0,0,-96));check(lib.inject_skill_test_input(player,2),name+' input');stage('aim');return
  t=now()-stamp
  if state['stage']=='aim' and t>.25:
   if case['name']=='invalid':
    test_wall=lib.spawn_skill_test_wall(player);test_wall.set_actor_scale3d(u.Vector(.2,4,20));test_wall.set_actor_location(start+u.Vector(200,0,400),False,True);test_wall.set_actor_hidden_in_game(True)
   aim.set_component_tick_enabled(False);check(aim.update_target_location(u.Vector(*case['request']))==(case['name']!='invalid'),'landing validity');ground=aim.aim_location;f=u.Vector(*case['forward']);r=u.Vector(*case['right']);center=ground+f*D.leap_contact_offset.x+r*D.leap_contact_offset.y;case['center']=vec(center)
   target.set_actor_location(center+f*case['local_target'][0]+r*case['local_target'][1]+u.Vector(0,0,start.z-ground.z),False,True)
   decals=[]
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
    for d in a.get_components_by_class(u.DecalComponent):
     m=d.get_decal_material()
     if isinstance(m,u.MaterialInstanceDynamic) and m.get_editor_property('parent')==(D.leap_impact_indicator_material or D.target_indicator_material) and abs(d.decal_size.y-D.radius)<.1:decals.append(d)
   check(len(decals)==1,'one radial impact preview');decal=decals[0];m=decal.get_decal_material();p=decal.get_world_location()
   check(math.hypot(p.x-center.x,p.y-center.y)<.1,'preview center uses sword contact');check(m.get_scalar_parameter_value('WorldRadius')==D.radius,'preview radius matches damage');check(decal.decal_size.y==D.radius and decal.decal_size.z==D.radius,'circle decal bounds')
   if D.leap_impact_indicator_material:
    facing=m.get_vector_parameter_value('ShapeForward');origin=m.get_vector_parameter_value('ShapeOrigin');check(math.hypot(facing.r-f.x,facing.g-f.y)<.01,'plan rotation matches cast');check(math.hypot(origin.r-center.x,origin.g-center.y)<.1,'plan origin matches VFX')
   overlay_material=m
   arm=player.get_component_by_class(u.SpringArmComponent)
   if arm:arm.target_offset=u.Vector(center.x-player.get_actor_location().x,center.y-player.get_actor_location().y,0)
   stage('settle_preview');return
  if state['stage']=='settle_preview' and t>.5:
   if case['name'] in ['crater_center','rotated','invalid']:u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(case['name']+'-preview.png')).as_posix()+'" -nosuffix')
   stage('confirm');return
  if state['stage']=='confirm' and t>.4:
   if case['name']=='invalid':mouse('LeftMouseButton');check(aim.is_targeting(),'invalid cannot confirm')
   mouse('RightMouseButton' if case['name'] in ['cancel','invalid'] else 'LeftMouseButton');check(not aim.is_targeting(),'confirmation/cancel closes preview');stage('flight');return
  if state['stage']=='flight':
   case['peak']=max(case['peak'],player.get_actor_location().z-start.z)
   if case['fx_seen'] and t-case['impact_time']>.3 and not case.get('adjusted'):
    case['adjusted']=True
    if case['name']=='recovery_cancel':lib.interrupt_skill_test(player,True)
    if case['name'] in ['leave_ring','enter_ring']:
     pos=target.get_actor_location();center=u.Vector(*case['center']);pos.x=center.x+(230 if case['name']=='leave_ring' else 450);target.set_actor_location(pos,False,True)
   hp=lib.read_test_attribute(target,'Health')
   if not case['samples'] or hp!=case['samples'][-1]['hp']:
    case['samples'].append(dict(t=t,hp=hp))
   if case['name']=='ring' and case['fx_seen']:
    age=t-case['impact_time']
    if .6<age<1.05 and not case.get('walking'):
     target.get_component_by_class(u.CharacterMovementComponent).set_movement_mode(u.MovementMode.MOVE_WALKING);case['walking']=True
    v=target.get_velocity();radial=target.get_actor_location()-u.Vector(*case['center'])
    if v.z>100 and v.x*radial.x+v.y*radial.y>0:case['launched']=True
   actors=u.GameplayStatics.get_all_actors_of_class(world,BP.generated_class())
   if actors and not case['fx_seen']:
    check(len(actors)==1,'one effect');p=actors[0].get_actor_location();c=u.Vector(*case['center']);check((p-c).length()<1,'actual VFX matches preview center');overlay_material.set_vector_parameter_value('Tint',u.LinearColor(0,1,1,1));overlay_material.set_scalar_parameter_value('Fill',0.);overlay_decal=u.GameplayStatics.spawn_decal_at_location(world,overlay_material,u.Vector(150,D.radius,D.radius),c+u.Vector(0,0,8),u.Rotator(pitch=-90,yaw=0,roll=0),8.);case['fx_seen']=True;case['impact_time']=t;case['effect']=vec(p);socket=player.mesh.get_socket_location('FX_Sword_Top');case['sword_error_xy']=math.hypot(socket.x-p.x,socket.y-p.y);check(case['sword_error_xy']<60,'calibrated contact stays at sword')
   u.GameplayStatics.get_player_camera_manager(world,0).stop_all_camera_shakes(True)
   for delay in [.35,1.2,2.5]:
    key='shot_'+str(delay)
    if case['name'] in ['crater_center','rotated'] and case['fx_seen'] and t-case['impact_time']>delay and not case.get(key):
     u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(case['name']+'-overlay_'+str(delay)+'.png')).as_posix()+'" -nosuffix');case[key]=True
   if t<4.2:return
   if case['name']=='leap_far':check(case['peak']>730,'far jump exceeds 730cm');check(abs(player.get_actor_location().x-start.x-900)<5,'900cm landing')
   if case['name']=='leap_near':check(300<case['peak']<400,'near jump height 300-400cm')
   hp=lib.read_test_attribute(target,'Health');case['damage']=10000-hp
   changes=[s for s in case['samples'] if s['hp']<10000]
   expected={'crater_center':1,'leap_near':1,'leap_far':1,'gap':0,'crack':1,'ring':1,'overlap':2,'outside':0,'rotated_crack':1,'cancel':0,'recovery_cancel':1,'leave_ring':0,'enter_ring':1}[case['name']]
   check(len(changes)==expected,case['name']+' phase hit count')
   if changes:
    age=changes[0]['t']-case['impact_time'];case['first_damage_age']=age
    if case['name']=='ring':check(age>=1.05,'ring waits for burst');check(case.get('launched',False),'radial upward launch')
    if case['name'] in ['crack','rotated_crack']:check(age>.1 and age<1.1,'crack grows before burst')
   check((hp<10000)==case['expected_hit'],case['name']+' damage boundary');check(case['fx_seen']==(case['name'] not in ['cancel','invalid']),case['name']+' effect presence');check(lib.read_test_attribute(player,'Resource')==0,'zero resource');case['result']='passed';stage('next')
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
