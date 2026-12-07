"""Actual quick-cast input plus passive/locked trajectory preview geometry and lifecycle."""
import unreal as u,time,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ProjectilePrediction';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');state={'stage':'start','checks':[]};began=time.monotonic();world=player=target=aim=wall=None;start=None;stamp=0.;cd=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,n):
 assert ok,n
 if n not in state['checks']:state['checks'].append(n)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(n):
 global stamp
 state['stage']=n;stamp=now()
def dec():
 a=[c for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor) for c in a.get_components_by_class(u.DecalComponent) if c.component_has_tag('Umbra.ProjectilePrediction')]
 check(len(a)==1,'single reusable prediction decal');return a[0]
def point(v):check(lib.inject_lab_ground_click(player,v,False),'position cursor')
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(e=''):
 state.update(result='failed' if e else 'passed',error=e)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2))
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,aim,wall,start,cd
 try:
  assert time.monotonic()-began<180,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();target=lib.prepare_skill_test(world);target.set_actor_location(start+u.Vector(3000,3000,0),False,True)
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
   point(start+u.Vector(650,0,-96));stage('ready');return
  t=now()-stamp
  if state['stage']=='ready' and t>.6:
   d=dec();m=d.get_decal_material();check(d.is_visible() and not aim.is_targeting(),'passive preview does not enter targeting mode')
   check(abs(m.get_scalar_parameter_value('Length')-w.target_line_length)<1,'full range');check(abs(m.get_scalar_parameter_value('HalfWidth')-w.target_line_half_width)<.1,'actual strip width')
   shot('ready');target.set_actor_location(start+u.Vector(600,0,0),False,True);stage('enemy');return
  if state['stage']=='enemy' and t>.3:
   check(abs(dec().get_decal_material().get_scalar_parameter_value('Length')-600)<3,'stops at first enemy center');shot('enemy')
   target.set_actor_location(start+u.Vector(3000,3000,0),False,True);wall=lib.spawn_skill_test_wall(player);wall.set_actor_scale3d(u.Vector(.2,4,20));wall.set_actor_location(start+u.Vector(400,0,400),False,True);stage('wall');return
  if state['stage']=='wall' and t>.3:
   length=dec().get_decal_material().get_scalar_parameter_value('Length');state['wall_length']=length
   check(abs(length-(400-10-w.projectile_radius))<5,'wall uses projectile box clearance');shot('wall');wall.destroy_actor();wall=None
   lib.inject_skill_test_input(player,2);stage('other');return
  if state['stage']=='other' and t>.3:
   check(aim.is_targeting() and not dec().is_visible(),'other skill preview suppresses passive indicator')
   k=u.Key();k.import_text('RightMouseButton');lib.inject_target_pointer(player,k,True);lib.inject_target_pointer(player,k,False)
   point(start+u.Vector(650,0,-96));stage('rearm');return
  if state['stage']=='rearm' and t>.3:
   check(dec().is_visible() and not aim.is_targeting(),'preview resumes after cancellation');lib.inject_skill_test_input(player,0);stage('cast');return
  if state['stage']=='cast':
   lib.inject_movement_test_input(player,u.Vector2D(1,0));point(player.get_actor_location()+u.Vector(0,500,-96))
   if .15<t<1.2:
    point3=start+u.Vector(w.target_line_length,0,0);loc=player.get_actor_location();delta=point3-loc;length=math.hypot(delta.x,delta.y);forward=player.get_actor_forward_vector()
    cosine=(forward.x*delta.x+forward.y*delta.y)/length;check(cosine>.9994,'moving actor continuously faces fixed endpoint')
    if 'fixed_endpoint' not in state:state['fixed_endpoint']=[point3.x,point3.y,point3.z]
    state['max_turn_degrees']=max(state.get('max_turn_degrees',0),abs(math.degrees(math.atan2(forward.y,forward.x))))
   if .15<t<w.get_release_delay()-.05:
    d=dec();m=d.get_decal_material();f=m.get_vector_parameter_value('ShapeForward');o=m.get_vector_parameter_value('ShapeOrigin');p=player.get_actor_location()
    check(d.is_visible() and (f.r*delta.x+f.g*delta.y)/length>.9994,'prediction faces same fixed endpoint')
    check(math.hypot(o.r-p.x,o.g-p.y)<25,'windup origin follows moving caster');shot('locked') if not state.get('shot') else None;state['shot']=True
   waves=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile)
   if waves:
    state['launched']=True;point3=start+u.Vector(w.target_line_length,0,0);v=point3-waves[0].get_actor_location();q=waves[0].get_actor_forward_vector();check((q.x*v.x+q.y*v.y)/math.hypot(v.x,v.y)>.9994,'straight projectile travels toward selected point')
   if t>w.get_release_delay()+.12:check(not dec().is_visible(),'preview hidden after release and during cooldown')
   if t>2.5:
    check(state.get('max_turn_degrees',0)>5,'actor actually turns while strafing');check(not player.use_directional_cast_locomotion(),'facing lock cleared at cast end');check(player.get_component_by_class(u.CharacterMovementComponent).get_editor_property('orient_rotation_to_movement'),'movement orientation restored');check(state.get('launched',False),'quick cast launched without click confirmation');check(not aim.is_targeting(),'no lingering targeting state');finish()
 except Exception as e:u.log_error('PROJECTILE_PREDICTION_FAILED '+repr(e));finish(repr(e))
callback=u.register_slate_post_tick_callback(tick)

