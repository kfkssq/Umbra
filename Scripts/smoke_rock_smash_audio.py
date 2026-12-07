"""Rendered PIE: phase audio onset against actual spawned RockSmash Niagara activation."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RockSmashAudio'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash')
sounds=[d.strike_sound,d.rock_crack_sound,d.rock_burst_sound];assert all(sounds)
names=['PS_Impact_Small_Lava','PS_BarBar_Chain_Snakes','PS_BarBar_Ultimate_Impact_Triangle']
state=dict(stage='start',cases=[]);cases=['hit','empty','move_after_impact','cancel'];began=time.monotonic();world=player=target=aim=case=start=None;stamp=0;cd=0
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
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,aim,case,start,cd
 try:
  assert time.monotonic()-began<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   lib.inject_movement_test_input(player,u.Vector2D())
   for a in u.GameplayStatics.get_all_actors_of_class(world,bp.generated_class()):a.destroy_actor()
   player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   target.get_component_by_class(u.CapsuleComponent).set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_IGNORE)
   case=dict(name=cases.pop(0),audio={},visual={},samples=[]);state['cases'].append(case)
   assert lib.inject_skill_test_input(player,2);stage('aim');return
  t=now()-stamp
  if state['stage']=='aim' and t>.25:
   aim.set_component_tick_enabled(False);assert aim.update_target_location(start+u.Vector(350,0,-96))
   ground=aim.aim_location;center=ground+u.Vector(d.leap_contact_offset.x,d.leap_contact_offset.y,0)
   target.set_actor_location(center+u.Vector(0,1500 if case['name'] in ['empty','cancel'] else 0,start.z-ground.z),False,True)
   k=u.Key();k.import_text('RightMouseButton' if case['name']=='cancel' else 'LeftMouseButton');lib.inject_target_pointer(player,k,True);lib.inject_target_pointer(player,k,False)
   u.log('ROCK_AUDIO_CASE_START '+case['name']);stage('run');return
  if state['stage']!='run':return
  actors=u.GameplayStatics.get_all_actors_of_class(world,bp.generated_class())
  if actors:
   case.setdefault('spawn',t)
   for fx in actors[0].get_components_by_class(u.NiagaraComponent):
    if fx.get_name() in names and fx.is_active():case['visual'].setdefault(str(names.index(fx.get_name())),t)
   timelines=actors[0].get_components_by_class(u.TimelineComponent)
   if timelines:case['timeline_length']=timelines[0].get_timeline_length()
  playing=[lib.count_skill_test_sound(player,s) for s in sounds]
  for i,count in enumerate(playing):
   if count:case['audio'].setdefault(str(i),t)
  case['samples'].append(dict(t=t,playing=playing))
  if case['name']=='move_after_impact' and case.get('spawn') is not None and t-case['spawn']>.2:lib.inject_movement_test_input(player,u.Vector2D(0,1))
  if t<5.:return
  assert not any(playing),'phase sound tail leaked'
  if case['name']=='cancel':assert not actors and not case['audio'],'cancel played impact phases'
  else:
   assert len(case['audio'])==3 and len(case['visual'])==3,'missing sound or VFX phase'
   assert abs(case.get('timeline_length',0)-d.rock_crack_duration)<.01,'visual timeline differs from timing contract'
   for i in range(3):assert abs(case['audio'][str(i)]-case['visual'][str(i)])<.075,'audio not synchronized with actual VFX'
   assert abs(case['audio']['1']-case['audio']['0']-d.rock_crack_delay)<.075
   assert abs(case['audio']['2']-case['audio']['0']-d.rock_crack_delay-d.rock_crack_duration)<.075
  hp=lib.read_test_attribute(target,'Health');case['health']=hp
  assert (hp<10000)==(case['name'] in ['hit','move_after_impact']),'damage behavior changed'
  case['result']='passed';u.log('ROCK_AUDIO_CASE_END '+case['name']);stage('next')
 except Exception:u.log_error(traceback.format_exc());finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
