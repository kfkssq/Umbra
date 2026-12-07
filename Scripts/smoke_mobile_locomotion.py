"""Rendered mobile cast slowdown, directional animation, recovery and interruption smoke test."""
import unreal as u,time,json,math
from pathlib import Path
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
out=Path(u.Paths.project_saved_dir())/'MobileLocomotion';out.mkdir(exist_ok=True)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
state={'stage':'start','checks':[],'cases':[]};began=time.monotonic();world=player=None;start=None;stage_time=0.;case=None;cd=0;base_speed=500.
cases=[('front',0,1,'Jog_Fwd'),('right',1,0,'Jog_Right'),('left',-1,0,'Jog_Left'),('back',0,-1,'Jog_Bwd'),('interrupt',1,0,'Jog_Right'),('base_change',0,1,'Jog_Fwd')]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,n):
 assert ok,n
 if n not in state['checks']:state['checks'].append(n)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(n):
 global stage_time
 state['stage']=n;stage_time=now()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if player:lib.set_skill_test_attribute(player,'MoveSpeed',base_speed)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,start,case,cd,base_speed
 try:
  assert time.monotonic()-began<240,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();base_speed=lib.read_test_attribute(player,'MoveSpeed');state['base_speed']=base_speed;check(base_speed>0,'read valid GAS movement speed')
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   check(w.cast_while_moving and abs(w.mobile_cast_move_speed_multiplier-.7)<.001,'saved 70% mobile cast')
   stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   name,x,y,anim=cases.pop(0);lib.set_skill_test_attribute(player,'MoveSpeed',base_speed)
   player.get_component_by_class(u.CharacterMovementComponent).stop_movement_immediately();player.set_actor_location(start,False,True);player.set_actor_rotation(u.Rotator(),True)
   target=lib.prepare_skill_test(world);target.set_actor_location(start+u.Vector(3000,3000,0),False,True)
   case=dict(name=name,axis=[x,y],expected=anim,samples=[],seen=False);state['cases'].append(case)
   lib.inject_lab_ground_click(player,start+u.Vector(600,0,-96),False);stage('prepare');return
  if state['stage']=='prepare':
   lib.inject_lab_ground_click(player,player.get_actor_location()+u.Vector(600,0,-96),False)
   lib.inject_movement_test_input(player,u.Vector2D(*case['axis']))
   if now()-stage_time>.6:check(lib.inject_skill_test_input(player,0),'hotkey cast');stage('cast')
   return
  if state['stage']=='cast':
   t=now()-stage_time;lib.inject_movement_test_input(player,u.Vector2D(*case['axis']))
   if case['name']=='interrupt' and t>.35 and not case.get('cancelled'):
    lib.interrupt_skill_test(player,False);case['cancelled']=True
   if case['name']=='base_change' and t>.35 and not case.get('changed'):
    lib.set_skill_test_attribute(player,'MoveSpeed',650);case['changed']=True
   expected_base=650 if case.get('changed') else base_speed
   speed=lib.read_test_attribute(player,'MoveSpeed');move=player.get_component_by_class(u.CharacterMovementComponent)
   if .2<t<1.1 and not case.get('cancelled'):
    check(abs(speed-expected_base*.7)<1,'GAS cast speed reduced with current base: '+str(speed)+' / '+str(expected_base));check(abs(move.max_walk_speed-speed)<1,'movement follows GAS')
    check(player.use_directional_cast_locomotion(),'directional pose active during mobile cast')
    value=lib.read_cast_locomotion(player);case['samples'].append([round(t,3),value,speed])
    if value.startswith(case['expected']+'|'):case['seen']=True
    if t>.65 and not case.get('shot'):
     u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(case['name']+'.png')).as_posix()+'" -nosuffix');case['shot']=True
   if case.get('cancelled') and t>.45:check(abs(speed-expected_base)<1,'interrupt restores speed')
   if t<2.4:return
   if case['name']!='interrupt':check(case['seen'],case['name']+' correct actual BlendSpace sample')
   check(abs(speed-expected_base)<1,'end restores latest base speed');check(not player.use_directional_cast_locomotion(),'directional override ends')
   check(move.get_editor_property('orient_rotation_to_movement'),'orientation restored')
   check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile),'projectile cleanup')
   case['result']='passed';lib.inject_movement_test_input(player,u.Vector2D(0,0));stage('next')
 except Exception as e:u.log_error('MOBILE_LOCOMOTION_FAILED '+repr(e));finish(repr(e))
callback=u.register_slate_post_tick_callback(tick)

