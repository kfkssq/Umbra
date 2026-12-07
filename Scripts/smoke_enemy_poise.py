"""Opt in only Dark Knight and verify real attack/poise interaction in rendered PIE."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyDevelopment';out.mkdir(exist_ok=True)
bp=u.load_asset('/Game/Enemies/DarkKnight/BP_Enemy_DarkKnight')
u.get_default_object(bp.generated_class()).get_component_by_class(u.UmbraEnemyControlComponent).set_editor_property('use_poise_reactions',True)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
assert level.load_level('/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery')
state={'stage':'start','checks':[]};began=time.monotonic();world=e=p=cc=anim=None;stamp=0
L=u.UmbraSkillEditorLibrary
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def hit():
 check(L.apply_defense_test_hit(p,e,False),'settled physical hit')
 tag=u.GameplayTag();tag.import_text('(TagName="Event.Combat.HitReceived")')
 u.AbilitySystemLibrary.send_gameplay_event_to_actor(e,tag,u.GameplayEventData(event_tag=tag,instigator=p,target=e))
def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'stage1-pie.json').write_text(json.dumps(state,indent=2))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,e,p,cc,anim
 try:
  assert time.monotonic()-began<120,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<8:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   e=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0];cc=e.get_component_by_class(u.UmbraEnemyControlComponent);anim=e.mesh.get_anim_instance()
   for a in [p,e]:
    for n,v in [('HealthRegen',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(a,n,v)
   check(e.get_component_by_class(u.UmbraEnemyDefenseComponent).get_editor_property('physical_hit_capacity')==4,'four poise points configured')
   p.set_actor_location(e.get_actor_location()+u.Vector(140,0,0),False,True);e.set_actor_rotation(u.Rotator(),False);e.set_editor_property('ai_behavior_enabled',True)
   state['hp']=L.read_test_attribute(p,'Health');stage('attacking');return
  t=now()-stamp;m=anim.get_current_active_montage()
  if s=='attacking' and m and .1<anim.montage_get_position(m)<.3:
   for i in range(3):hit();check(not cc.is_controlled(),'poise prevents interruption')
   check(anim.get_current_active_montage()==m,'legacy event does not steal attack montage');stage('continued');return
  if s=='continued' and L.read_test_attribute(p,'Health')<state['hp']:
   check(True,'attack still deals damage after three hits');stage('breakwait');return
  if s=='breakwait' and m and .1<anim.montage_get_position(m)<.3:
   state['break_x']=e.get_actor_location().x;hit();check('KNOCKBACK' in str(cc.state),'fourth hit breaks into knockback');stage('broken');return
  if s=='broken' and t>.8:
   check(e.get_actor_location().x<state['break_x']-25,'break moves collision capsule away from hit')
   check(not cc.is_controlled(),'knockback finishes')
   stage('partial');return
  if s=='partial' and t>2.5:
   check('RECOVERING' in str(e.get_component_by_class(u.UmbraEnemyDefenseComponent).physical_phase),'poise naturally starts recovering');hit();check(not cc.is_controlled(),'positive recovered poise protects again');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)


