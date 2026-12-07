"""Audio-enabled rendered PIE. Read actual playing components, with current targeting and independent lifetimes."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'BattleSkillAudio';lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
names=['BreachSlash','SwordStorm','LeapSlam','Guard','StoneRecovery','BattleFocus']
defs=[u.load_asset('/Game/Skills/Greystone/DA_'+n) for n in names]
clips={r['name']:u.load_asset('/Game/Skills/Greystone/Audio/Battle/SW_'+r['name']) for r in json.loads((out/'recipes.json').read_text())}
cases=[(i,'full') for i in range(6)]+[(i,'cancel') for i in [0,1,2,4,5]]+[(3,'damage'),(4,'fall_cancel'),(1,'recall'),(1,'death')]
expected=[['WaveCharge','WaveRelease','WaveFlight'],['OrbitSummon','OrbitPass','SoftEnd'],['LeapRise','LeapLand'],['ShieldRaise','SoftEnd'],['RecoveryCharge','RecoveryVanish','RecoveryFall','RecoveryLand'],['FocusStart','SoftEnd']]
state=dict(stage='start',cases=[]);began=time.monotonic();world=player=aim=start=case=None;stamp=0;cd=0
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
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def mouse():
 k=u.Key();k.import_text('LeftMouseButton');assert lib.inject_target_pointer(player,k,True);lib.inject_target_pointer(player,k,False)
def tick(dt):
 global world,player,aim,start,case,cd
 try:
  assert time.monotonic()-began<360,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent);start=player.get_actor_location()
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   i,mode=cases.pop(0);player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   target.set_actor_location(start+u.Vector(1400,0,0),False,True)
   lib.set_skill_test_attribute(player,'Health',100);lib.set_skill_test_attribute(player,'HealthRegen',0)
   case=dict(skill=names[i],slot=i,mode=mode,heard={},checks=[]);state['cases'].append(case)
   stage('precast');return
  if state['stage']=='precast':
   i=case['slot']
   if i in [0,2]:lib.inject_lab_ground_click(player,start+u.Vector(350,0,-96),False)
   if now()-stamp<.4:return
   assert lib.inject_skill_test_input(player,i),'input'
   if i in [0,2] and not defs[i].quick_cast:stage('aim')
   else:stage('run')
   return
  if state['stage']=='aim':
   if now()-stamp<.15:return
   aim.set_component_tick_enabled(False);assert aim.update_target_location(start+u.Vector(350,0,-96)),'aim';mouse();stage('run');return
  if state['stage']!='run':return
  t=now()-stamp;i=case['slot'];mode=case['mode']
  playing={n:lib.count_skill_test_sound(player,s) for n,s in clips.items()}
  for n,count in playing.items():
   if count:
    entry=case['heard'].setdefault(n,dict(first=t,last=t,max_count=count));entry['last']=t;entry['max_count']=max(entry['max_count'],count)
  cancel_at=2.65 if mode=='fall_cancel' else .08
  if mode in ['cancel','fall_cancel'] and t>cancel_at and not case.get('interrupted'):
   lib.interrupt_skill_test(player,False);case['interrupted']=t
  if mode=='damage':
   if t>.9 and not case.get('hit'):
    assert lib.apply_skill_audio_test_damage(player,5);case['hit']=True
    assert lib.read_test_attribute(player,'Shield')>0
   if t>1.8 and not case.get('break'):
    assert lib.apply_skill_audio_test_damage(player,100);case['break']=True
    assert lib.read_test_attribute(player,'Shield')==0
  if i==1 and mode=='full' and t>3 and not case.get('coexist'):
   assert lib.inject_skill_test_input(player,3);case['coexist']=True
  if mode in ['recall','death'] and t>3 and not case.get('ended'):
   if mode=='recall':assert lib.inject_skill_test_input(player,1)
   else:lib.set_skill_test_attribute(player,'Health',0)
   case['ended']=t
  duration=([3,12,4,6,7,defs[5].focus_duration+3][i] if mode=='full' else (4 if mode=='damage' else (4.5 if mode in ['fall_cancel','recall','death'] else 2.5)))
  if t>duration:
   heard=case['heard']
   if mode=='full':
    for n in expected[i]:assert n in heard,'missing '+n
    if i==1:assert heard['OrbitPass']['last']>8,'orbit audio stopped with summon/other cast'
   if mode in ['cancel','fall_cancel']:
    for n in ['WaveRelease','OrbitSummon','LeapLand','RecoveryLand','FocusStart']:assert n not in heard,'resolution on cancelled cast '+n
    for n in ['WaveCharge','RecoveryCharge','RecoveryVanish','RecoveryFall','OrbitPass']:assert playing[n]==0,'cancel leaked '+n
   if mode=='damage':assert 'ShieldHit' in heard and 'ShieldBreak' in heard and 'SoftEnd' not in heard,'shield event separation'
   if mode in ['recall','death']:
    assert 'OrbitPass' in heard and heard['OrbitPass']['last']<case['ended']+.3,'orbit continued after end'
    assert playing['OrbitPass']==0
   if mode=='full' and i in [0,2,4]:
    for n in ['WaveFlight','LeapLand','RecoveryLand']:assert playing[n]==0,'end leaked '+n
   case['result']='passed';aim.set_component_tick_enabled(True);stage('next')
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
