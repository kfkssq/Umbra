"""PIE images and camera sweep in the real dungeon; no map/geometry saves."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CutawaySample';out.mkdir(exist_ok=True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
start=time.monotonic();stamp=start;state='load';busy=False;index=0;report={'samples':[]};region=None
mode='region' if (out/'authored.json').exists() else 'baseline'
locations=[(-33412,-28178,-2137),(-33000,-27000,-2137),(-32800,-26000,-2100),(-32100,-25000,-2050),(-30900,-24300,-2050)]
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic()
def finish(error=''):
 report['error']=error;(out/(mode+'.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
 if error:u.log_error(error)
 if L.is_in_play_in_editor():L.editor_request_end_play()
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,pawn,pc,cam,boom,index,region,sweep,fade_samples,initial_slots,collision,entry,route
 if busy:return
 busy=True
 try:
  assert time.monotonic()-start<600,state
  t=time.monotonic()-stamp
  if state=='load':
   assert L.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main');stage('wait');return
  if state=='wait' and t>3:L.editor_request_begin_play();stage('pie');return
  if state=='pie' and t>10:
   game=E.get_game_world();assert game
   pawn=u.GameplayStatics.get_player_pawn(game,0);pc=u.GameplayStatics.get_player_controller(game,0)
   cam=pc.get_component_by_class(u.UmbraCameraPresentationComponent);boom=pawn.get_component_by_class(u.SpringArmComponent)
   pawn.get_component_by_class(u.CharacterMovementComponent).disable_movement();boom.set_editor_property('enable_camera_lag',False)
   if mode=='region':
    region=next(iter(u.GameplayStatics.get_all_actors_of_class(game,u.UmbraCutawayRegion)))
    initial_slots=region.get_managed_slot_count();assert initial_slots>0
    collision={c.get_path_name():str(c.get_collision_enabled()) for a in u.GameplayStatics.get_all_actors_of_class(game,u.Actor) for c in a.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('UmbraCameraManaged')}
    report['managed_slots']=initial_slots;report['managed_components']=len(collision)
   stage('place');return
  if state=='place':
   pos=u.Vector(*locations[index]);ground=u.NavigationSystemV1.project_point_to_navigation(E.get_game_world(),pos-u.Vector(0,0,90),None,None,u.Vector(250,250,450))
   if ground:pos=ground+u.Vector(0,0,92)
   pawn.set_actor_location(pos,False,True)
   report['samples'].append(dict(position=[pos.x,pos.y,pos.z],projected=bool(ground)))
   stage('shot');return
  if state=='shot' and t>3:
   if region:
    report['samples'][-1].update(fade=region.get_fade(),hard_hidden=cam.get_cutaway_count())
    assert region.get_fade()>.99
   u.SystemLibrary.execute_console_command(E.get_game_world(),'HighResShot 1280x720 filename="'+(out/('%s_%d.png'%(mode,index))).as_posix()+'"');stage('next');return
  if state=='next' and t>1:
   index+=1
   if index==len(locations):
    if not region:finish();return
    pawn.set_actor_location(u.Vector(*report['samples'][2]['position']),False,True)
    sweep=0;report['sweep']=[];stage('sweep_setup');return
   stage('place')
  if state=='sweep_setup':
   tier=sweep//12;yaw=(sweep%12)*30
   while cam.get_zoom_tier()!=tier:cam.step_zoom(1 if tier>cam.get_zoom_tier() else -1)
   boom.set_world_rotation(u.Rotator(pitch=-55,yaw=yaw,roll=0),False,False)
   stage('sweep');return
  if state=='sweep' and t>.7:
   rotation=boom.get_world_rotation()
   assert abs(rotation.pitch+55)<.1 and abs(rotation.roll)<.1,str(rotation)
   report['sweep'].append(dict(tier=cam.get_zoom_tier(),yaw=rotation.yaw,pitch=rotation.pitch,roll=rotation.roll,fade=region.get_fade(),slots=region.get_managed_slot_count(),hard_hidden=cam.get_cutaway_count()))
   assert region.get_fade()>.99 and region.get_managed_slot_count()==initial_slots
   if sweep in [0,9,12,15,18,24,27,30]:u.SystemLibrary.execute_console_command(E.get_game_world(),'HighResShot 1280x720 filename="'+(out/('sweep_%02d.png'%sweep)).as_posix()+'"')
   sweep+=1
   if sweep<36:stage('sweep_setup');return
   entry=pawn.get_actor_location();pawn.set_actor_location(u.Vector(-29400,-26050,entry.z),False,True);stage('edge');return
  if state=='edge' and t>1:
   report['exit_hysteresis']=region.get_fade();assert region.get_fade()>.99
   pawn.set_actor_location(u.Vector(-29100,-26050,entry.z),False,True);fade_samples=[];stage('exit');return
  if state=='exit':
   fade_samples.append(region.get_fade())
   if t<1:return
   report['exit_fade']=fade_samples;assert region.get_fade()<.01 and any(.05<x<.95 for x in fade_samples)
   pawn.set_actor_location(entry,False,True);fade_samples=[];stage('enter');return
  if state=='enter':
   fade_samples.append(region.get_fade())
   if t<1:return
   report['enter_fade']=fade_samples;assert region.get_fade()>.99 and any(.05<x<.95 for x in fade_samples)
   now={c.get_path_name():str(c.get_collision_enabled()) for a in u.GameplayStatics.get_all_actors_of_class(E.get_game_world(),u.Actor) for c in a.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('UmbraCameraManaged')}
   assert collision==now;report['collision_unchanged']=True
   boom.set_world_rotation(u.Rotator(pitch=-55,yaw=0,roll=0),False,False)
   while cam.get_zoom_tier()!=1:cam.step_zoom(-1 if cam.get_zoom_tier()>1 else 1)
   a=u.Vector(*report['samples'][1]['position']);b=u.Vector(*report['samples'][2]['position'])
   route=u.NavigationSystemV1.find_path_to_location_synchronously(E.get_game_world(),a,b)
   report['cave_route']=dict(valid=bool(route and route.is_valid()),partial=bool(route and route.is_partial()))
   assert route and route.is_valid() and not route.is_partial()
   pawn.set_actor_location(a,False,True);pawn.get_component_by_class(u.CharacterMovementComponent).set_movement_mode(u.MovementMode.MOVE_WALKING)
   u.AIHelperLibrary.simple_move_to_location(pc,b);entry=a;stage('walk');return
  if state=='walk' and t>4:
   report['walk_distance']=(pawn.get_actor_location()-entry).length();assert report['walk_distance']>100
   finish();return
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
