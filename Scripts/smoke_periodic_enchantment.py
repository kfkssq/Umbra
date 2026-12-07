"""PIE input smoke: slot1 mode toggle, real enemy click, ranged repeat, melee restore and Shift+LMB."""
import unreal as u,time,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'DamageMigration'/'PeriodicPIE';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');state={'stage':'start','checks':[],'waves':[]};began=time.monotonic();world=player=target=aim=None;start=None;stamp=0;cd=0;click_at=0
# Transient test tuning only: no asset save or formal balance defaults.
w.set_editor_property('use_level_damage', True)
f=u.UmbraSkillDamageFormula()
f.set_editor_property('minimum',u.ScalableFloat(90.0))
f.set_editor_property('maximum',u.ScalableFloat(90.0))
f.set_editor_property('power_coefficient',u.ScalableFloat(0.8))
w.set_editor_property('base_hit_damage',f)
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,n):
 assert ok,n
 if n not in state['checks']:state['checks'].append(n)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(n):
 global stamp
 state['stage']=n;stamp=now()
def key(n,pressed):
 k=u.Key();k.import_text(n);lib.inject_target_pointer(player,k,pressed)
def point(v):check(lib.inject_lab_ground_click(player,v,False),'cursor positioned')
def visible():return any(c.is_visible() for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor) for c in a.get_components_by_class(u.DecalComponent) if c.component_has_tag('Umbra.ProjectilePrediction'))
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(e=''):
 state.update(result='failed' if e else 'passed',error=e)
 if world:
  key('LeftMouseButton',False);key('LeftShift',False);u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,indent=2))
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,aim,start,cd,click_at
 try:
  assert time.monotonic()-began<180,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();target=lib.prepare_skill_test(world);target.set_actor_location(start+u.Vector(900,0,0),False,True)
   check(lib.configure_periodic_enchantment_test(player,0),'periodic fixture equipped and school selected')
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   u.SystemLibrary.execute_console_command(world,'umbra.Damage.Log 1');cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
   check(w.toggle_primary_attack_mode and not aim.is_wave_attack_mode(),'starts in melee mode');point(target.get_actor_location());stage('idle');return
  if state['stage']=='wait':return
  t=now()-stamp;waves=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile)
  if state['stage']=='idle' and t>.4:
   check(not visible(),'no idle indicator');lib.inject_skill_test_input(player,0);stage('toggle');return
  if state['stage']=='toggle' and t>.4:
   check(aim.is_wave_attack_mode() and not waves and not visible(),'1 toggles mode without cast or indicator');shot('mode-on');point(target.get_actor_location());stage('click');return
  if state['stage']=='click' and t>.25:key('LeftMouseButton',True);click_at=now();stage('enemy');return
  if state['stage']=='enemy':
   health=lib.read_test_attribute(target,'Health');last=state.get('last_health',10000.0)
   if health<last:state.setdefault('losses',[]).append(round(last-health,3))
   state['last_health']=health
   if t>.08:key('LeftMouseButton',False)
   if visible():state['enemy_indicator']=True
   for a in waves:
    if a.get_name() not in state['waves']:state['waves'].append(a.get_name());state.setdefault('times',[]).append(round(now()-click_at,3))
   if .2<t<.4:shot('enemy-cast') if not state.get('shot') else None;state['shot']=True
   check(math.hypot(player.get_actor_location().x-start.x,player.get_actor_location().y-start.y)<25,'900cm target attacked without melee chase')
   if t>w.get_release_delay()+1 and t<w.cooldown_seconds-.1:check(not visible(),'no indicator between attacks')
   if t<w.cooldown_seconds+w.get_release_delay()+.6:return
   check(state.get('losses',[])[:4]==[1.0,40.0,40.0,20.0],'actual direct1 then DOT40/40/20');check(len(state['waves'])>=2,'existing autoattack repeats waves');check(state.get('enemy_indicator'),'indicator appears only during cast');check(lib.read_test_attribute(target,'Health')<10000,'wave damages clicked enemy')
   lib.inject_skill_test_input(player,0);stage('off');return
  if state['stage']=='off' and t>1.8:
   check(not aim.is_wave_attack_mode() and not visible(),'1 toggles back and hides indicator')
   target.set_actor_location(player.get_actor_location()+u.Vector(150,0,0),False,True);lib.set_skill_test_attribute(target,'Health',10000);point(target.get_actor_location());stage('melee_click');return
  if state['stage']=='melee_click' and t>.25:key('LeftMouseButton',True);stage('melee');return
  if state['stage']=='melee':
   if t>.08:key('LeftMouseButton',False)
   check(not waves,'mode off has no wave')
   if t<1.4:return
   check(lib.read_test_attribute(target,'Health')<10000,'melee attack restored');lib.inject_skill_test_input(player,0);stage('shift_setup');return
  if state['stage']=='shift_setup' and t>1.5:
   check(aim.is_wave_attack_mode(),'mode reenabled');target.set_actor_location(start+u.Vector(3000,3000,0),False,True)
   start=player.get_actor_location();point(start+u.Vector(400,300,-96));key('LeftShift',True);stage('shift_down');return
  if state['stage']=='shift_down' and t>.3:key('LeftMouseButton',True);stage('shift');return
  if state['stage']=='shift':
   if t>.1:key('LeftMouseButton',False);key('LeftShift',False)
   if visible():state['shift_indicator']=True
   for a in waves:
    state.setdefault('shift_waves',[])
    if a.get_name() not in state['shift_waves']:state['shift_waves'].append(a.get_name())
    f=a.get_actor_forward_vector();check(f.x*.8+f.y*.6>.99,'Shift+LMB launches toward cursor')
   check(math.hypot(player.get_actor_location().x-start.x,player.get_actor_location().y-start.y)<25,'Shift+LMB does not issue ground move')
   if t<w.cooldown_seconds+1:return
   check(len(state.get('shift_waves',[]))==1 and state.get('shift_indicator'),'one directional wave per Shift click');check(not visible(),'no idle preview after cast');finish()
 except Exception as e:u.log_error('WAVE_ATTACK_MODE_FAILED '+repr(e));finish(repr(e))
callback=u.register_slate_post_tick_callback(tick)

