"""Epic Spell Impact: readback and real hit/cancel PIE; verify dispatch in log. No asset saves."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'EpicSpellImpact'
lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
sound=u.load_asset('/Game/Skills/Greystone/Audio/SW_SwordWave_DeepHeavy')
assert d.projectile_sound==sound and sound
contact=u.load_asset('/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact')
library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows=[e for e in library.events if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==d.skill_id]
assert len(rows)==1 and list(rows[0].sounds)==[contact] and d.impact_sound is None
state=dict(stage='start',cases=[]); began=time.monotonic(); world=player=aim=start=case=target=None; stamp=0.; cd=0
cases=['hit','cancel']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,start,case,target,cd
 try:
  assert time.monotonic()-began<150,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   name=cases.pop(0);player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   target.set_actor_location(start+u.Vector(600 if name=='hit' else d.target_line_length+600,0,0),False,True)
   case=dict(name=name,played=False,health_before=lib.read_test_attribute(target,'Health'));state['cases'].append(case);stage('pre');return
  if state['stage']=='pre':
   lib.inject_lab_ground_click(player,start+u.Vector(800,0,-96),False)
   if now()-stamp<.4:return
   assert lib.inject_skill_test_input(player,0)
   if not d.quick_cast:
    assert aim.update_target_location(start+u.Vector(800,0,-96))
    key=u.Key();key.import_text('LeftMouseButton');lib.inject_target_pointer(player,key,True);lib.inject_target_pointer(player,key,False)
   case['start']=now();u.log('EPIC_IMPACT_CASE_START '+case['name']);stage('run');return
  if state['stage']!='run':return
  t=now()-stamp;playing=lib.count_skill_test_sound(player,sound)
  if playing:case['played']=True;case.setdefault('first',t);case['last']=t
  if case['name']=='cancel' and t>.05 and not case.get('cancelled'):
   lib.interrupt_skill_test(player,False);case['cancelled']=True
  health=lib.read_test_attribute(target,'Health')
  if case['name']=='hit' and health<case['health_before']:
   case['hit']=True;assert playing==0,'flight audio continued after collision'
  if t>d.get_release_delay()+d.target_line_length/d.projectile_initial_speed+1.:
   assert playing==0,'flight sound leaked'
   assert case['played']==(case['name']!='cancel'),'unexpected playback'
   if case['name']=='hit':assert case.get('hit'),'target not hit'
   case['end']=now();case['result']='passed';u.log('EPIC_IMPACT_CASE_END '+case['name']);stage('next')
 except Exception as e:u.log_error(traceback.format_exc());finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)
