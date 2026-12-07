"""Skill 1 Ezreal presentation, hit bounds, travel timing and cleanup. No saves."""
import unreal as u,time,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SlashWaveVFX';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[],cases=[]);began=time.monotonic();world=player=aim=target=marker=wall=None;case=None;stage_time=0.;cd=0;start=None
cases=['wave_hit','wave_edge_in','wave_edge_out','wave_range_in','wave_range_out','wave_moving']
leap=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
arc=u.load_asset('/Game/Skills/Greystone/FX/NS_EzrealSlash02_Projectile')
assert arc
assert u.get_default_object(wave.projectile_visual_class).get_editor_property('Projectile')==arc
assert abs(wave.projectile_visual_rotation.roll)<.01
if '-PreviewCandidate' in u.SystemLibrary.get_command_line():
 wave.set_editor_properties(dict(projectile_mesh=None,projectile_material=None,projectile_effect=None,projectile_niagara=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/NS_SonicBlade'),impact_effect=None,impact_niagara=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/NS_Hit_Blade')))
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,n):
 assert ok,n
 state['checks'].append(n)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(n):
 global stage_time
 state['stage']=n;stage_time=now()
def attr(a,n):return lib.read_test_attribute(a,n)
def mouse(n):
 k=u.Key();k.import_text(n);check(lib.inject_target_pointer(player,k,True),'press '+n);check(lib.inject_target_pointer(player,k,False),'release '+n)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd));level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'mobile-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,target,marker,wall,case,cd,start,stage_time
 try:
  assert time.monotonic()-began<240,'timeout '+state['stage']
  if case and state['stage'] in ['cursor','confirm']:lib.inject_lab_ground_click(player,u.Vector(*case['cursor']),False)
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent);start=player.get_actor_location()
   check(wave.targeted_direction and not wave.projectile_mesh and not wave.projectile_effect and 'BP_SlashWave_Ezreal' in wave.projectile_visual_class.get_path_name(),'saved imported VFX and targeting')
   check(wave.quick_cast and wave.target_line_length==1500,'saved quick cast and extended range')
   check(wave.resource_cost==0 and leap.resource_cost==0,'saved zero costs')
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');stage('next');return
  if state['stage']=='next':
   if not cases:
    check(lib.inject_skill_test_input(player,2),'other skill input');stage('other_preview');return
   name=cases.pop(0);player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world);target.set_actor_scale3d(u.Vector(1,1,1))
   lib.set_skill_test_attribute(player,'Resource',0.);lib.set_skill_test_attribute(player,'Health',100.);lib.set_skill_test_attribute(player,'HealthRegen',0.)
   iswave=name.startswith('wave');distance=600 if iswave else (100 if name=='leap_near' else 400)
   point=start+u.Vector(distance,0,-96);case=dict(name=name,cursor=[point.x,point.y,point.z],flight=[],fx_seen=False,air_ignore=False,apex=0.);state['cases'].append(case)
   x=600.;y=0.
   if name=='wave_edge_in':y=wave.target_line_half_width-1
   if name=='wave_edge_out':y=wave.target_line_half_width+1
   if name=='wave_range_in':x=wave.target_line_length-1
   if name=='wave_range_out':x=wave.target_line_length+1
   if name=='wave_moving':x=3000
   if not iswave:x=distance;y=120.
   target.set_actor_location(start+u.Vector(x,y,0),False,True)
   if name=='leap_crowd':target.set_actor_scale3d(u.Vector(1,1,4));target.set_actor_location(start+u.Vector(180,0,160),False,True)
   if name=='leap_wall':
    wall=lib.spawn_skill_test_wall(player);wall.set_actor_scale3d(u.Vector(.2,4,20));wall.set_actor_location(start+u.Vector(200,0,400),False,True)
   check(lib.inject_lab_ground_click(player,u.Vector(*case['cursor']),False),'position mouse before hotkey');stage('quick_cast');return
  if state['stage']=='other_preview' and now()-stage_time>.3:
   check(aim.is_targeting(),'skill 3 still opens preview');mouse('RightMouseButton');check(not aim.is_targeting(),'skill 3 preview cancels');finish();return
  if case and case['name']=='wave_moving' and state['stage'] in ['quick_cast','pressed','flight']:
   lib.inject_movement_test_input(player,u.Vector2D(1,0))
  if state['stage']=='quick_cast' and now()-stage_time>.3:
   check(lib.inject_skill_test_input(player,0),'skill 1 key down');stage('pressed');return
  if state['stage']=='pressed' and now()-stage_time>.1:
   check(not aim.is_targeting(),'no preview or click confirmation')
   # Moving the mouse after key down must not redirect the attack.
   lib.inject_lab_ground_click(player,start+u.Vector(0,400,-96),False)
   stage('flight');stage_time-=.1;return
  if state['stage']=='flight':
   name=case['name'];t=now()-stage_time;pos=player.get_actor_location();height=pos.z-start.z;case['apex']=max(case['apex'],height)
   if not name.startswith('wave'):
    case['flight'].append([t,pos.x,pos.y,pos.z]);response=player.get_component_by_class(u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)
    case['collision_response']=str(response)
    if height>50:
     if 'IGNORE' in str(response).upper():case['air_ignore']=True
     if name!='leap_interrupt':check('IGNORE' in str(response).upper(),'airborne ignores pawns')
    if marker and lib.count_storm_hit_particles_near(marker,leap.strike_effect,8)>0:
     case['fx_seen']=True;check(height<15,'ground FX only after landing')
     if not case.get('fx_shot'):
      u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'-impact.png')).as_posix()+'" -nosuffix');case['fx_shot']=True
    if name=='leap_far' and .55<t<.7 and not case.get('apex_shot'):
     u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'leap-apex.png').as_posix()+'" -nosuffix');case['apex_shot']=True
    if name=='leap_interrupt' and height>80 and not case.get('interrupted'):
     lib.interrupt_skill_test(player,True);case['interrupted']=True
   projectiles=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile)
   if projectiles and name!='wave_moving':check(abs(projectiles[0].get_actor_location().y-start.y)<5,'key-down direction locked after cursor moves')
   if name=='wave_moving':
    moved=math.hypot(pos.x-start.x,pos.y-start.y);case['moved']=moved
    if .25<t<.4:check(moved>30,'continuous movement during windup')
    if projectiles:
     case['mobile_wave_seen']=True
     if not case.get('moving_shot') and t>wave.get_release_delay()+.1:
      u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'mobile-moving.png').as_posix()+'" -nosuffix');case['moving_shot']=True
     check(projectiles[0].get_actor_forward_vector().x>.98,'mobile cast retains aimed direction')
   if name=='wave_range_out':
    if projectiles:
     case.setdefault('first_wave_time',t);case['last_wave_time']=t
     case['last_wave_distance']=projectiles[0].get_actor_location().x-start.x
    elif 'first_wave_time' in case and 'wave_end_time' not in case:
     case['wave_end_time']=t
     expected=wave.get_release_delay()+wave.target_line_length/wave.projectile_initial_speed
     check(abs(t-expected)<.1,'wave reaches maximum range at recovery blend within 100ms')
   if name=='wave_hit' and projectiles:
    p=projectiles[0].get_actor_location();w=wave.target_line_half_width
    for y in [-w,w]:u.SystemLibrary.draw_debug_line(world,p+u.Vector(-70,y,0),p+u.Vector(70,y,0),u.LinearColor(0,1,1,1),0.,2.)
   if name=='wave_hit' and projectiles and t>wave.get_release_delay()+.12 and not case.get('vfx_shot'):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'mobile-flight.png').as_posix()+'" -nosuffix');case['vfx_shot']=True
    visuals=u.GameplayStatics.get_all_actors_of_class(world,wave.projectile_visual_class)
    case['visuals']=[str(a.get_actor_transform()) for a in visuals]
    check(len(visuals)==1 and any(c.is_active() and c.get_asset()==arc for a in visuals for c in a.get_components_by_class(u.NiagaraComponent)),'EzrealSlash02 active')
    check(abs(visuals[0].get_actor_scale3d().x*wave.projectile_visual_reference_width-2*wave.target_line_half_width)<.01,'visual scale follows indicator width')
    check(all(not c.is_active() for a in visuals for c in a.get_components_by_class(u.ProjectileMovementComponent)),'vendor movement disabled')
    case['bounds']=[str(u.SystemLibrary.get_component_bounds(c)) for a in visuals for c in a.get_components_by_class(u.NiagaraComponent)]
   if name=='wave_hit' and projectiles and t>wave.get_release_delay()+.4 and not case.get('late_shot'):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'mobile-flight-late.png').as_posix()+'" -nosuffix');case['late_shot']=True
   if t<2.8:return
   if name=='wave_moving':
    check(case.get('mobile_wave_seen') and case['moved']>150,'mobile cast launches and movement continues');lib.inject_movement_test_input(player,u.Vector2D(0,0))
    check(player.get_component_by_class(u.CharacterMovementComponent).get_editor_property('orient_rotation_to_movement'),'movement orientation restored')
   hp=attr(target,'Health');case['hp']=hp;check(attr(player,'Resource')==0,name+' zero cost')
   if name.startswith('wave'):
    expected=name in ['wave_hit','wave_edge_in','wave_range_in'];check((hp<10000)==expected,name+' center boundary damage')
    check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile),'projectile cleanup')
    check(not u.GameplayStatics.get_all_actors_of_class(world,wave.projectile_visual_class),'cosmetic Blueprint cleanup')
    if name=='wave_range_out':check('wave_end_time' in case and case['last_wave_distance']>wave.target_line_length-100,'observed full-range flight and end timing')
   else:
    check(case['air_ignore'],'observed pawn collision disabled in flight')
    check('BLOCK' in str(player.get_component_by_class(u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)).upper(),'pawn collision restored')
    if name=='leap_interrupt':check(case.get('interrupted') and not case['fx_seen'] and hp==10000,'interrupt produces no slam')
    else:
     check(case['apex']>240,'jump higher than old 160cm');check(case['fx_seen'],'actual effect spawned at selected ground')
     check(math.hypot(pos.x-case['ground'][0],pos.y-case['ground'][1])<5,'actual landing matches preview')
     if name!='leap_crowd':check(hp<10000,'actual leap damages target')
   if marker:marker.destroy_actor();marker=None
   case['result']='passed';stage('next')
 except Exception as e:u.log_error('ACTUAL_TARGETING_FAILED '+repr(e));finish(repr(e))
callback=u.register_slate_post_tick_callback(tick)







