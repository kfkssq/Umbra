"""No captures or asset saves: real GAS reactions, radial launch and full recovery in PIE."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ExplosionKnockdownBinding';out.mkdir(exist_ok=True)
chain_test='-ExplosionChainTest' in u.SystemLibrary.get_command_line()
if chain_test:
 for path in ['/Game/Enemies/DarkKnight/BP_KnightNormal','/Game/Enemies/DarkKnight/BP_KnightElite','/Game/Enemies/Skeleton/BP_SkeletonNormal','/Game/Enemies/Skeleton/BP_SkeletonElite']:
  bp=u.load_asset(path)
  u.get_default_object(bp.generated_class()).get_editor_property('statuses').set_editor_property('enable_poison_fire_chain',True)
  u.BlueprintEditorLibrary.compile_blueprint(bp)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
began=time.monotonic();stage='start';index=-1;results=[]
cases=[(chain_test,7,3),(chain_test,3,7)]
def finish(error=''):
 global closing,close_handle
 (out/('chain.json' if chain_test else 'pie.json')).write_text(json.dumps(dict(result='failed' if error else 'passed',error=error,cases=results),indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);closing=time.monotonic();close_handle=u.register_slate_post_tick_callback(close)
def close(dt):
 if level.is_in_play_in_editor() or time.monotonic()-closing<3:return
 u.unregister_slate_post_tick_callback(close_handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,player,targets,controls,statuses,index,stamp,starts,entry
 try:
  assert time.monotonic()-began<180,'timeout '+stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   targets=[next(e for e in enemies if e.get_actor_label()=='Formation_'+key+'_R3C2') for key in ['KnightNormal','SkeletonNormal','KnightElite','SkeletonElite']]
   for e in enemies:
    e.set_editor_property('ai_behavior_enabled',False)
    if e.get_controller():e.get_controller().set_actor_tick_enabled(False)
    if e not in targets:e.set_actor_enable_collision(False);e.set_actor_hidden_in_game(True)
   player.set_actor_location(u.Vector(2500,3000,100),False,True)
   controls=[e.get_editor_property('crowd_control') for e in targets]
   statuses=[e.get_component_by_class(u.UmbraEnemyStatusComponent) for e in targets]
   stage='next'
  now=u.GameplayStatics.get_time_seconds(world)
  if stage=='next':
   index+=1
   if index==len(cases):finish();return
   chain,prime,trigger=cases[index]
   entry=dict(chain=chain,prime=prime,trigger=trigger,enemies=[]);results.append(entry)
   for i,(e,c,s) in enumerate(zip(targets,controls,statuses)):
    assert not c.is_controlled(),'previous recovery incomplete'
    assert c.get_editor_property('recovery_profile') and c.get_editor_property('use_poise_reactions')
    e.set_actor_location(u.Vector(3000,3000+[0,-160,160,1200][i],100),False,True)
    e.character_movement.stop_movement_immediately();e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
    for name,value in [('Health',200.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('Armor',0.),('MagicResistance',0.),('DodgeChance',0.),('BlockChance',0.)]:assert L.set_skill_test_attribute(e,name,value),name
    assert s.get_editor_property('enable_poison_fire_chain')==chain
    assert s.get_editor_property('poison_fire_push_speed')==150
    assert s.get_editor_property('poison_fire_launch_speed')==300
    entry['enemies'].append(dict(name=e.get_actor_label(),phases=[],max_height=0.,radial_distance=0.))
   stamp=now;stage='settle';return
  if stage=='settle':
   if now-stamp<1:return
   starts=[e.get_actor_location() for e in targets]
   entry['outside_health']=L.read_test_attribute(targets[3],'Health')
   assert L.apply_elemental_status_test_hit(player,targets[0],1.,cases[index][1])
   stamp=now;stage='trigger';return
  if stage=='trigger':
   # Separate frame while light recoil is still active: explosion must upgrade it.
   assert L.apply_elemental_status_test_hit(player,targets[0],10.,cases[index][2])
   stamp=now;stage='motion'
  if stage=='motion':
   for i,(e,c,start,row) in enumerate(zip(targets,controls,starts,entry['enemies'])):
    phase=str(c.state)
    if not row['phases'] or row['phases'][-1]!=phase:row['phases'].append(phase)
    delta=e.get_actor_location()-start;row['max_height']=max(row['max_height'],delta.z)
    row['radial_distance']=delta.x if i==0 else delta.y*(-1 if i==1 else 1)
   if now-stamp<10:return
   for row,c in zip(entry['enemies'][:3],controls[:3]):
    assert all(any(p in s for s in row['phases']) for p in ['AIRBORNE','DOWNED','GETTING_UP']),row
    assert row['max_height']>20 and row['radial_distance']>25,row
    assert not c.is_controlled(),row
   assert not controls[3].is_controlled()
   assert L.read_test_attribute(targets[3],'Health')==entry['outside_health'],'outside damaged'
   entry['result']='passed';stage='next'
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
