"""Real audio-device PIE: existing focus one-shots, accepted refresh, failures and sustain cleanup.
No assets are saved. Counts are IsPlaying observations, not a listening acceptance test.
"""
import unreal as u,time,json,traceback,sys
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
import audit_focus_start_audio
assert audit_focus_start_audio.r.get('result')=='passed',audit_focus_start_audio.r
out=Path(u.Paths.project_saved_dir())/'FocusStartAudio';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
assert d.cast_voice is None and d.cast_sound is None and d.active_sound is None
assert d.resolve_voice.get_name()=='Greystone_Effort_Attack' and d.strike_sound.get_name()=='SW_FocusStart'
p=d.enchantment_audio[u.UmbraWeaponDamageType.POISON]
assert abs(p.interval_min-.15)<.001 and abs(p.interval_max-.5)<.001
sounds={'voice':d.resolve_voice,'start':d.strike_sound,'fire':d.focus_loop_sound}
sounds.update({n:u.load_asset('/Game/Skills/Greystone/Audio/SW_Enchantment_'+n) for n in ['ColdWind','Sparkly','Underwater','Sizzle14','Sizzle12']})
cases=[-1,0,1,2,3,4,5];state={'stage':'start','cases':[]};began=time.monotonic();world=player=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def command(s):u.SystemLibrary.execute_console_command(world,s)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'PIE.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if world:command('umbra.Skills.IgnoreCooldowns 1')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def press():
 assert L.inject_skill_test_input(player,5)
def tick(dt):
 global world,player
 try:
  assert time.monotonic()-began<300,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<14:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
   command('umbra.Skills.IgnoreCooldowns 1');state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   school=cases.pop(0);assert L.configure_element_school_test(player,5,school)
   c={'school':school,'edges':{'voice':[],'start':[]},'previous':{},'gaps':[]};state['cases'].append(c);state['case']=c
   # Test original rule: interrupt before .55s resolution must produce no one-shots.
   state['stamp']=u.GameplayStatics.get_time_seconds(world);press();state['stage']='cancel';return
  age=u.GameplayStatics.get_time_seconds(world)-state['stamp'];c=state['case']
  counts={n:L.count_skill_test_sound(player,s) for n,s in sounds.items()}
  if age>.05:L.inject_skill_test_input(player,5,False)
  if state['stage']=='cancel':
   assert not any(counts.values()),'pre-resolution cancellation played audio: '+str(counts)
   if age>.12 and not c.get('interrupted'):L.interrupt_skill_test(player,False);c['interrupted']=True
   if age>1:
    c['cancel_checked']=True;state['stamp']=u.GameplayStatics.get_time_seconds(world);press();state['stage']='run'
   return
  for n in ['voice','start']:
   assert counts[n]<=1,'duplicate '+n
   if counts[n] and not c['previous'].get(n):c['edges'][n].append(age)
  active=counts['Sizzle14']+counts['Sizzle12'];assert active<=1,'overlapping poison accents'
  if active and not c.get('accent') and 'end' in c:c['gaps'].append(age-c['end'])
  if not active and c.get('accent'):c['end']=age
  c['accent']=active;c['previous']=counts
  if age<.45:assert not counts['voice'] and not counts['start'],'audio before resolution'
  if 1<age<3 or 5<age<7:
   expected=['fire'] if c['school']==0 else ['ColdWind','Sparkly'] if c['school']==2 else ['Underwater'] if c['school']==4 else []
   for n in ['fire','ColdWind','Sparkly','Underwater']:assert counts[n]==int(n in expected),'sustain wrong '+str(counts)
   c['sustain_checked']=True
  if age>3.5 and not c.get('refresh'):
   assert all(len(v)==1 for v in c['edges'].values()),'missing or repeated initial one-shots '+str(c)
   # Enable actual cooldown before accepted refresh, then attempt a blocked recast.
   command('umbra.Skills.IgnoreCooldowns 0');press();c['refresh']=True
  if age>6.2 and not c.get('failed'):
   press();c['failed']=True
  if age>8:
   assert all(len(v)==2 for v in c['edges'].values()),'refresh or cooldown failure audio count '+str(c)
  if age>10.5:
   assert not any(counts.values()),'audio leaked after expiry '+str(counts)
   assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual),'focus actor leaked'
   c['cleanup_checked']=True
  if age>16.5:
   assert c.get('sustain_checked') and c.get('cleanup_checked')
   command('umbra.Skills.IgnoreCooldowns 1');state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
