"""Two spaced screenshots in the actual dungeon, unchanged lighting and normal gameplay camera."""
import unreal as u,time,json,math,traceback
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve()
exec(compile((project/'Scripts/configure_pull_boundary_review.py').read_text(encoding='utf-8-sig'),'configure_pull_boundary_review.py','exec'),globals())
out=project/'Saved/PullGroundContinuityReview';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
map_path='/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main'
assert level.load_level(map_path)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');radius=d.recovery_pull_radius
sites=[('dark_floor',[-33412.563412,-28178.880048,-2137.553363]),('gate_steps',[-4660.65697,-5260.,3659.52797])]
stage='start';began=time.monotonic();decal=None;index=-1;report={'map':map_path,'radius':radius,'lighting_changed':False,'camera_override':False,'production_binding':False,'samples':[]};snapshots=set()
def now():return u.GameplayStatics.get_time_seconds(world)
receiver_changes=[]

def restore_receivers():
 for component,value in receiver_changes:
  try:
   if u.SystemLibrary.is_valid(component):component.set_editor_property('receives_decals',value)
  except (TypeError,RuntimeError):
   # Streamed-out/ended PIE components no longer have an underlying UObject.
   pass
 receiver_changes.clear()

def filter_receivers():
 # Review fixture only. Never save these per-world changes or apply globally in production.
 restore_receivers()
 allowed=set();excluded=set()
 for actor in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
  for component in actor.get_components_by_class(u.StaticMeshComponent):
   mesh=component.static_mesh
   if not mesh:continue
   origin,extent,_=u.SystemLibrary.get_component_bounds(component)
   if abs(origin.x-center.x)>extent.x+radius or abs(origin.y-center.y)>extent.y+radius or abs(origin.z-center.z)>extent.z+160:continue
   name=mesh.get_name().lower()
   # Exclude known architectural/prop receivers, retaining floor rubble and base meshes.
   ground=not any(word in name for word in ['wall','column','trim','gate','root','ivy','candle','torch','urn','skull','skeleton','spiderweb','sphere_inverse','fence'])
   (allowed if ground else excluded).add(mesh.get_path_name())
   if not ground and component.get_editor_property('receives_decals'):
    receiver_changes.append((component,True));component.set_editor_property('receives_decals',False)
 report['receiver_inventory'].append(dict(site=sites[index][0],allowed=sorted(allowed),excluded=sorted(excluded)))
def save(): (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def finish(err=''):
 global decal
 report['error']=err;save()
 if decal and u.SystemLibrary.is_valid(decal):decal.destroy_component(decal)
 decal=None
 restore_receivers()
 settings.set_editor_property('bThrottleCPUWhenNotForeground',old);u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
def prepare():
 global index,stamp,stage,decal
 if decal:decal.destroy_component(decal);decal=None
 index=(index+1)%len(sites)
 player.character_movement.stop_movement_immediately();player.set_actor_location(u.Vector(*sites[index][1]),False,True)
 player.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
 stamp=now();stage='settle'
def tick(dt):
 global stage,world,player,pc,stamp,decal,mid,center,row,cycle_start
 try:
  if time.monotonic()-began>360:finish();return
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<15 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   pc=u.GameplayStatics.get_player_controller(world,0)
   u.WidgetLayoutLibrary.remove_all_widgets(world);u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   # Only the unsaved PIE pawn is excluded as a receiver, not shared enemy/material assets.
   player.mesh.set_editor_property('receives_decals',False)
   prepare();return
  if not level.is_in_play_in_editor():finish();return
  if stage=='settle' and now()-stamp>3:
   center=player.get_actor_location()-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
   filter_receivers()
   height=d.height_tolerance
   decal=u.GameplayStatics.spawn_decal_at_location(world,mat,u.Vector(height+24,radius,radius),center,u.Rotator(pitch=-90,yaw=0,roll=0),0);assert decal
   decal.set_fade_screen_size(0);mid=decal.create_dynamic_material_instance();assert mid
   mid.set_scalar_parameter_value('WorldRadius',radius)
   row={'name':sites[index][0],'center':[center.x,center.y,center.z],'radius':radius,'boundary':'uncut maximum-radius circle; same shading as target-circle Preview=1','receiver_mask':'component exclusion only; no slope opacity clipping on ground','wind_width':12.,'wind_opacity':.8}
   report['samples'].append(row);report['samples']=report['samples'][-4:];save();stamp=now();cycle_start=now();stage='show';return
  if stage=='show':
   age=(now()-cycle_start)%3.5;duration=d.recovery_vanish_time/d.play_rate
   strength=min(1.,age/.12)*max(0.,min(1.,1-(age-duration)/.2))
   mid.set_scalar_parameter_value('Age',age);mid.set_scalar_parameter_value('Strength',strength)
   if sites[index][0] not in snapshots and .7<age<1.4:
    u.SystemLibrary.execute_console_command(world,'HighResShot 1600x900 filename="'+(out/(sites[index][0]+'.png')).as_posix()+'"')
    snapshots.add(sites[index][0]);row['capture']=sites[index][0]+'.png';save()
   if now()-stamp>22:
    if len(snapshots)==len(sites):finish();return
    prepare()
 except Exception:finish(traceback.format_exc())
report['receiver_inventory']=[]
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)


