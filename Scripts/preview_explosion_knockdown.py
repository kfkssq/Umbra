"""Unsaved motion review: existing knight/skeleton recovery, short radial launch. Two stills only."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ExplosionKnockdownReview';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector())
camname=camera.get_name()
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
began=time.monotonic();stage='start';rows=[];shots=[]
def finish(err=''):
 report={'result':'failed' if err else 'passed','error':err,'horizontal_speed':150,'vertical_speed':300,'shots':shots,'enemies':rows,'production_bound':False}
 (out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,targets,controls,starts,stamp,cam,pc
 try:
  assert time.monotonic()-began<110,'timeout'
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   if not pc:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   targets=[next(e for e in enemies if e.get_actor_label()=='Formation_'+key+'_R3C2') for key in ['KnightNormal','SkeletonNormal']]
   for e in enemies:
    e.set_editor_property('ai_behavior_enabled',False)
    if e.get_controller():e.get_controller().set_actor_tick_enabled(False)
    if e not in targets:e.set_actor_hidden_in_game(True);e.set_actor_enable_collision(False)
   for i,e in enumerate(targets):
    e.set_actor_location(u.Vector(-120 if i==0 else 120,0,100),False,True)
    e.character_movement.stop_movement_immediately();e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
   controls=[e.get_editor_property('crowd_control') for e in targets]
   for c in controls:assert c.get_editor_property('recovery_profile')
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
   focus=u.Vector(0,0,85);cam.set_actor_location(focus+u.Vector(350,-700,320),False,True)
   cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),focus),False)
   stamp=u.GameplayStatics.get_time_seconds(world);stage='settle';return
  pc.set_view_target_with_blend(cam,0)
  now=u.GameplayStatics.get_time_seconds(world)
  if stage=='settle':
   if now-stamp<3:return
   starts=[e.get_actor_location() for e in targets]
   system=u.load_asset('/Game/Asset/Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Large_001_01')
   effect=u.NiagaraFunctionLibrary.spawn_system_at_location(world,system,u.Vector(0,0,100),u.Rotator(),u.Vector(1,1,1),True,False)
   effect.set_variable_float('User.EXP_Size',800.);effect.activate(True)
   for i,c in enumerate(controls):
    p=c.get_editor_property('recovery_profile')
    rows.append(dict(enemy=targets[i].get_class().get_path_name(),profile=p.get_path_name(),phases=[],max_height=0.,distance=0.,downed_seconds=p.get_editor_property('downed_duration')))
    c.launch(u.Vector(-150 if i==0 else 150,0,300))
   stamp=now;stage='motion';return
  elapsed=now-stamp
  for i,(e,c) in enumerate(zip(targets,controls)):
   phase=str(c.state)
   if not rows[i]['phases'] or rows[i]['phases'][-1]!=phase:rows[i]['phases'].append(phase)
   delta=e.get_actor_location()-starts[i];rows[i]['max_height']=max(rows[i]['max_height'],delta.z)
   rows[i]['distance']=(delta.x**2+delta.y**2)**.5
  if elapsed>.2 and 'air' not in shots:
   u.SystemLibrary.execute_console_command(world,'HighResShot 1280x720 filename="'+(out/'Air.png').as_posix()+'"');shots.append('air')
  if all('DOWNED' in str(c.state) for c in controls) and 'down' not in shots:
   u.SystemLibrary.execute_console_command(world,'HighResShot 1280x720 filename="'+(out/'Down.png').as_posix()+'"');shots.append('down')
  if elapsed>12:
   for c,row in zip(controls,rows):
    assert any('AIRBORNE' in s for s in row['phases']) and any('DOWNED' in s for s in row['phases']),row
    assert not c.is_controlled(),'recovery incomplete'
   finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
