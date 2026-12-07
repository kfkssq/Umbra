"""Rendered PIE: actual input, orbit cadence, continuous flame and retirement; dispatch in log."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'OrbitAudio'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');fire=d.orbit_loop_sound;sword=d.sustain_pulse_sound
assert fire.get_editor_property('looping') and not sword.get_editor_property('looping')
rows=[e for e in u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default').events if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==d.skill_id]
assert len(rows)==1 and len(rows[0].sounds)==3
impact=u.load_asset('/Game/Skills/Greystone/Audio/SW_OrbitSword_FireImpact')
for cue,variant in zip(rows[0].sounds,[6,37,68]):
 blade=u.load_asset('/Game/Asset/BattleSoundLibrary/Combined_Clips__Battle/Sword/OnFlesh/SwordOnFlesh_'+str(variant))
 assert u.UmbraSkillEditorLibrary.configure_orbit_impact_layers(cue,blade,impact),'Saved mixer must contain both nonlooping layers at unity gain'
assert abs(d.orbit_pass_volume-.6)<.001 and abs(d.orbit_loop_volume-.3)<.001
state=dict(stage='start',cases=[],period=d.orbit_period);cases=['hit_recall','empty','expiry','death','cancel_windup'];began=time.monotonic();world=player=target=case=None;cd=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'mix-pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,case,cd
 try:
  assert time.monotonic()-began<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');state['stage']='next';return
  if state['stage']=='next':
   if not cases:finish();return
   name=cases.pop(0);target=lib.prepare_skill_test(world);assert target
   lib.set_skill_test_attribute(player,'Health',100.)
   case=dict(name=name,start=u.GameplayStatics.get_time_seconds(world),samples=[],passes=[]);state['cases'].append(case)
   u.log('ORBIT_AUDIO_CASE_START '+name);state['stage']='run';return
  if state['stage']!='run':return
  t=u.GameplayStatics.get_time_seconds(world)-case['start'];name=case['name'];end=11.5 if name=='expiry' else 5.
  lib.inject_skill_test_input(player,1,t<.08 or (name in ['hit_recall','empty'] and end<t<end+.08))
  target.set_actor_location(player.get_actor_location()+u.Vector(0,1000 if name in ['empty','cancel_windup'] else 180,0),False,True)
  if name=='death' and t>3 and not case.get('killed'):lib.set_skill_test_attribute(player,'Health',0.);case['killed']=True
  if name=='cancel_windup' and t>.08 and not case.get('cancelled'):lib.interrupt_skill_test(player,False);case['cancelled']=True
  actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword)
  fp=lib.count_skill_test_sound(player,fire);sp=lib.count_skill_test_sound(player,sword)
  if sp and not case.get('last_pass',0):case['passes'].append(t)
  case['last_pass']=sp
  visible=any(a.get_component_by_class(u.StaticMeshComponent).is_visible() for a in actors)
  case['samples'].append(dict(t=t,fire=fp,pass_playing=sp,visible=visible,count=len(actors),health=lib.read_test_attribute(target,'Health')))
  if t<end+1.:return
  samples=case['samples'];assert not actors and fp==0 and sp==0,'audio or sword leaked after retirement'
  if name=='cancel_windup':assert not any(s['fire'] or s['pass_playing'] or s['count'] for s in samples),'cancel spawned sound'
  else:
   live=[s for s in samples if s['visible'] and s['t']>1.5];assert live and all(s['fire']==1 for s in live),'flame interrupted during active orbit'
   assert len(case['passes'])>=2,'missing repeated passes'
   intervals=[b-a for a,b in zip(case['passes'],case['passes'][1:])]
   assert all(abs(x-d.orbit_period)<.15 for x in intervals),'pass cadence differs from orbit period'
   case['intervals']=intervals
  if name in ['empty','cancel_windup']:assert samples[-1]['health']==10000,'unexpected empty damage'
  else:assert samples[-1]['health']<10000,'missing hit damage'
  case['result']='passed';u.log('ORBIT_AUDIO_CASE_END '+name);state['stage']='next'
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
