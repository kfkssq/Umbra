"""Formal slot5 flow and interruption regression; no capture and no animation overrides."""
import unreal as u,time,json,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill5PullProduction';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');duration=d.recovery_vanish_time/d.play_rate
report={'cases':[]};names=['full','cancel_early','cancel_middle','cancel_late','movement_cancel','override_knockdown','enemy_death','caster_death'];index=-1;began=time.monotonic();stage='start';cooldown=None

def now():return u.GameplayStatics.get_time_seconds(world)
def cc(e):return e.get_component_by_class(u.UmbraEnemyControlComponent)
def anim(e):return e.mesh.get_anim_instance()
def rings(e):return [c for c in e.get_components_by_class(u.DecalComponent) if c.component_has_tag('Umbra.PullIndicator')]
def record(): (out/'integration.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def finish(error=''):
 global stage
 report['error']=error;report['passed']=not bool(error)
 if error and 'row' in globals():report['failed_case']=row
 record()
 if cooldown is not None:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cooldown))
 settings.set_editor_property('bThrottleCPUWhenNotForeground',old);u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 stage='teardown'
def tick(dt):
 global stage,world,player,targets,stamp,index,row,cast,aim,cooldown,changed,pos
 try:
  if stage=='teardown':
   if level.is_in_play_in_editor():return
   u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-began<240,'timeout '+stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   cooldown=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   assert d.recovery_pull_speed==250 and d.recovery_pull_acceleration==450
   stage='setup'
  if stage=='setup':
   index+=1
   if index==len(names):finish();return
   L.prepare_skill_test(world);player.set_actor_location(u.Vector(-2000,-2000,110),False,True)
   assert L.configure_element_school_test(player,4,-1)
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   targets=[next(e for e in enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C','BP_KnightElite_C','BP_SkeletonElite_C']]
   for e in enemies:e.set_actor_location(u.Vector(6000,6000,110),False,True)
   for i,e in enumerate(targets):
    e.mesh.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    e.set_actor_tick_enabled(True);e.set_editor_property('ai_behavior_enabled',False);e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
    for key,val in [('Health',10000.),('HealthRegen',0.),('MaxToughness',100.),('Toughness',0.)]:assert L.set_skill_test_attribute(e,key,val)
    e.set_actor_location([u.Vector(350,0,110),u.Vector(-530,0,110),u.Vector(0,350,150),u.Vector(0,-530,150)][i]+u.Vector(-2000,-2000,0),False,True)
    assert '/Review/' not in anim(e).get_class().get_path_name()
    assert '/Animation/Pull/' in cc(e).recovery_profile.pull.get_path_name()
   row={'name':names[index],'pull_seen':[False]*4,'events':{}};stamp=now();stage='settle';changed=False;return
  if stage=='settle':
   if now()-stamp<.6:return
   assert L.inject_skill_test_input(player,4)
   cast=now();stage='run';return
  t=now()-cast;name=names[index]
  if stage=='run':
   for i,e in enumerate(targets):
    if 'PULLED' in str(cc(e).state):
     row['pull_seen'][i]=True
     if t>.1:
      assert anim(e).get_editor_property('bControlPose'),str((e.get_name(),anim(e).get_class().get_path_name(),cc(e).recovery_profile.pull))
      assert not anim(e).get_editor_property('bPullMoving'),'old walk branch active'
      assert anim(e).get_editor_property('control_animation')==cc(e).recovery_profile.pull
    elif row['pull_seen'][i]:row['events'].setdefault('end_'+str(i),t)
   if name=='full':
    if aim.is_targeting() and 'confirmed' not in row['events']:
     aim.set_component_tick_enabled(False);assert aim.update_target_location(u.Vector(-2000,-2000,0))
     key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);L.inject_target_pointer(player,key,False);row['events']['confirmed']=t
    if u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava):row['events'].setdefault('landing',t)
    for i,e in enumerate(targets):
     if 'AIRBORNE' in str(cc(e).state):row['events'].setdefault('launch_'+str(i),t)
    if t<14:return
    assert all(row['pull_seen'])
    assert all(abs(row['events']['end_'+str(i)]-duration)<.18 for i in range(4))
    assert all('launch_'+str(i) in row['events'] for i in range(4))
    aim.set_component_tick_enabled(True)
   else:
    trigger={'cancel_early':.12,'cancel_middle':.8,'cancel_late':1.8,'movement_cancel':.8,'override_knockdown':.8,'enemy_death':.8,'caster_death':.8}[name]
    if not changed and t>=trigger:
     assert all(row['pull_seen'])
     if name=='override_knockdown':
      for e in targets:cc(e).knockdown(.2)
     if name=='enemy_death':assert L.apply_skill_audio_test_damage(targets[0],50000.)
     if name=='caster_death':assert L.apply_skill_audio_test_damage(player,50000.)
     else:L.interrupt_skill_test(player,name=='movement_cancel')
     pos=[e.get_actor_location() for e in targets];changed=True;row['events']['interrupt']=t;stamp=now();return
    if not changed:return
    if name=='movement_cancel' and not row.get('movement_guard_verified'):
     if now()-stamp<.2:return
     assert all('PULLED' in str(cc(e).state) for e in targets),'movement unexpectedly cancelled committed ascent'
     row['movement_guard_verified']=True
     L.interrupt_skill_test(player,False);pos=[e.get_actor_location() for e in targets];stamp=now();return
    if now()-stamp<.65:return
    for i,e in enumerate(targets):
     assert 'PULLED' not in str(cc(e).state),'pull remained after interruption'
     assert not rings(e),'pull ring leaked'
     assert (e.get_actor_location()-pos[i]).length()<2,'continued moving after cancel'
     assert not anim(e).get_editor_property('bPullMoving')
     if name=='override_knockdown':
      assert anim(e).get_editor_property('control_animation')!=cc(e).recovery_profile.pull
     else:assert not anim(e).get_editor_property('bControlPose'),'stuck control animation'
    if name=='override_knockdown' and now()-stamp<6:return
   assert all(not cc(e).is_controlled() for e in targets),'control not cleared'
   assert all(not anim(e).get_editor_property('bControlPose') for e in targets),'animation did not restore'
   assert all(not rings(e) for e in targets)
   row['passed']=True;report['cases'].append(row);record()
   if name=='enemy_death':targets[0].destroy_actor()
   stamp=now();stage='rest'
  if stage=='rest' and now()-stamp>.6:stage='setup'
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
