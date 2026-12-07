"""Real slot 3/5 casts against an opted-in Dark Knight, including shield and poise gates."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyDevelopment'
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'cases':[]};cases=[(2,'broken'),(4,'broken'),(2,'guarded'),(4,'guarded'),(2,'shield'),(4,'shield')]
began=time.monotonic();world=p=e=aim=case=cc=None;stamp=0;cd=0;start=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'stage2-pie.json').write_text(json.dumps(state,indent=2))
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if aim:aim.set_component_tick_enabled(True)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,p,e,aim,case,cc,start,cd
 try:
  assert time.monotonic()-began<240,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<8:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   e=L.prepare_skill_test(world);e.set_actor_tick_enabled(True);e.get_component_by_class(u.CharacterMovementComponent).set_movement_mode(u.MovementMode.MOVE_WALKING);cc=e.get_component_by_class(u.UmbraEnemyControlComponent)
   e.set_editor_property('ai_behavior_enabled',False);start=p.get_actor_location()
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   for a in [e,p]:
    for n,v in [('Health',10000.),('HealthRegen',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:check(L.set_skill_test_attribute(a,n,v),'set '+n)
   stage('next');return
  t=now()-stamp
  if s=='next':
   if not cases:finish();return
   if cc.is_controlled() or u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava):return
   slot,mode=cases.pop(0);case={'slot':slot+1,'mode':mode,'states':[]};state['cases'].append(case)
   check('GUARDED' in str(e.get_component_by_class(u.UmbraEnemyDefenseComponent).physical_phase),'poise fully restored between casts')
   L.set_skill_test_attribute(e,'Health',10000.);L.set_skill_test_attribute(e,'Shield',10000. if mode=='shield' else 0.)
   p.set_actor_location(start,False,True);p.set_actor_rotation(u.Rotator(),True)
   e.set_actor_location(start+u.Vector(350,0,0),False,True)
   if mode=='broken':
    for i in range(3):check(L.apply_defense_test_hit(p,e,False),'prepare three poise hits')
   check(L.inject_skill_test_input(p,slot),'activate slot '+str(slot+1));stage('aim');return
  if s=='aim':
   if not aim.is_targeting():return
   aim.set_component_tick_enabled(False)
   point=u.Vector(start.x+(350 if case['slot']==3 else 0),start.y,0)
   check(aim.update_target_location(point),'valid targeting: '+str(aim.target_status))
   d=u.load_asset('/Game/Skills/Greystone/'+('DA_LeapSlam' if case['slot']==3 else 'DA_StoneRecovery'))
   center=aim.aim_location+(u.Vector(d.leap_contact_offset.x,d.leap_contact_offset.y,0) if case['slot']==3 else u.Vector())
   e.set_actor_location(center+u.Vector(0,0,96),False,True)
   e.get_component_by_class(u.CharacterMovementComponent).stop_movement_immediately()
   case['before_hp']=L.read_test_attribute(e,'Health')
   key=u.Key();key.import_text('LeftMouseButton');check(L.inject_target_pointer(p,key,True),'confirm');L.inject_target_pointer(p,key,False)
   stage('observe');return
  if s=='observe':
   name=str(cc.state)
   if not case['states'] or case['states'][-1]!=name:case['states'].append(name)
   case['damage']=case['before_hp']-L.read_test_attribute(e,'Health')
   if t<10:return
   fallen=any('FALLING_DOWN' in x for x in case['states']);launched=any('AIRBORNE' in x for x in case['states'])
   if case['mode']=='broken':
    check(fallen,'slot '+str(case['slot'])+' first phase knocks down');check(launched,'same cast second phase launches');check(not cc.is_controlled(),'landing and get-up complete');check(case['damage']>0,'actual skill damage')
   else:check(not fallen and not launched,case['mode']+' prevents knockdown and launch')
   if case['mode']=='shield':check(case['damage']==0,'shield-only damage cannot authorize control chain')
   aim.set_component_tick_enabled(True);stage('next')
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
