"""Rendered/audio PIE: real skill damage, melee input, final-pose feet, and rage voice. No assets saved."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'AudioRefinement';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True);state=dict(stage='start',cases=[]);began=time.monotonic();world=player=target=aim=case=None;stamp=0;start=None;cd=0
names=['BreachSlash','SwordStorm','LeapSlam','Guard','StoneRecovery','BattleFocus'];defs=[u.load_asset('/Game/Skills/Greystone/DA_'+n) for n in names]
cases=[('feet250',250),('feet500',500),('feet750',750),('feet_side_cast',500),('feet_back_cast',500),('primary',500)]+[(names[i],i) for i in [0,1,2,4,5,3]]
if '-CombatOnly' in u.SystemLibrary.get_command_line():cases=[c for c in cases if not c[0].startswith('feet')]
if '-GuardOnly' in u.SystemLibrary.get_command_line():cases=[('Guard',3)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/('guard-pie.json' if '-GuardOnly' in u.SystemLibrary.get_command_line() else ('combat-pie.json' if '-CombatOnly' in u.SystemLibrary.get_command_line() else 'pie.json'))).write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,aim,start,case,cd
 try:
  assert time.monotonic()-began<300,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   assert player.get_component_by_class(u.UmbraAudioComponent).foot_contact_steps,'saved contact option missing'
   start=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   name,value=cases.pop(0);player.set_actor_location(start,False,True);target=L.prepare_skill_test(world)
   L.set_skill_test_attribute(player,'Health',100);L.set_skill_test_attribute(player,'HealthRegen',0)
   L.set_skill_test_attribute(player,'MoveSpeed',value if name.startswith('feet') else 500)
   case=dict(name=name,value=value,heard_voice=False,samples=[]);state['cases'].append(case)
   offset=u.Vector(1400,0,0) if name.startswith('feet') else (u.Vector(0,100,0) if name=='primary' else u.Vector(450 if value in [0,2] else (defs[1].orbit_radius if value==1 else 120),0,0))
   target.set_actor_location(start+offset,False,True);case['hp_before']=L.read_test_attribute(target,'Health');stage('pre');return
  if not case:return
  name=case['name'];v=case['value'];t=now()-stamp
  if state['stage']=='pre':
   if name in names and v in [0,2]:L.inject_lab_ground_click(player,start+u.Vector(450,0,-96),False)
   if t<.4:return
   if name in names:
    assert L.inject_skill_test_input(player,v)
    if v in [0,2] and not defs[v].quick_cast:stage('aim');return
   stage('run');case['start']=now();u.log('AUDIO_CASE '+name+' '+str(now()));return
  if state['stage']=='aim':
   if t<.25:return
   aim.set_component_tick_enabled(False);assert aim.update_target_location(start+u.Vector(450,0,-96))
   k=u.Key();k.import_text('LeftMouseButton');assert L.inject_target_pointer(player,k,True);L.inject_target_pointer(player,k,False)
   stage('run');case['start']=now();return
  if state['stage']!='run':return
  if name.startswith('feet'):
   if t<5:
    axis=u.Vector2D(1,0) if name=='feet_side_cast' else u.Vector2D(0,-1 if name=='feet_back_cast' else 1)
    L.inject_movement_test_input(player,axis)
    if 'cast' in name and int(t/1.4)>case.get('cast_index',-1):L.inject_skill_test_input(player,5);case['cast_index']=int(t/1.4)
   p=player.get_actor_location();h=player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height()
   case['samples'].append([now(),player.get_velocity().length(),player.mesh.get_socket_location('foot_l').z-p.z+h,player.mesh.get_socket_location('foot_r').z-p.z+h])
   duration=6.5
  elif name=='primary':
   if t<12 and int(t/1.1)>case.get('attack_index',-1):
    case['attack_index']=int(t/1.1);L.start_audio_test_attack(player,target)
   duration=14
  else:
   duration=12 if v==1 else (8 if v in [4,5] else 5)
   if v in [3,5] and L.count_skill_test_sound(player,defs[v].cast_voice if v==3 else defs[v].resolve_voice)>0:case['heard_voice']=True
  if t>duration:
   case['end']=now();case['hp_after']=L.read_test_attribute(target,'Health')
   if name=='primary' or name in names[:3]+[names[4]]:assert case['hp_after']<case['hp_before'],'no real damage '+name
   if name==names[5]:assert case['heard_voice'] and 'Effort_Attack' in defs[5].resolve_voice.get_name(),'rage voice not played'
   if name=='Guard':assert case['heard_voice'] and 'Status_Buffed' in defs[3].cast_voice.get_name(),'guard buff voice'
   case['result']='passed';aim.set_component_tick_enabled(True);stage('next')
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)


