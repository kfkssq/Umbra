"""Same real ground-click route for official control, single-change variants and current Greystone."""
import unreal as u,json,time,traceback,os
from pathlib import Path
variant=os.environ.get('UMBRA_ROGUE_VARIANT','OfficialControl')
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueOfficialBaseline'/variant;out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'variant':variant,'frames':[],'samples':[],'stages':[],'saved_player_modified':False,'audio_audition':False}
state='warm';started=stamp=time.monotonic();busy=False;world=p=None;pending=None;lastframe=-1;origin=0
def vec(v):return [v.x,v.y,v.z]
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic();r['stages'].append({'stage':s,'t':u.GameplayStatics.get_time_seconds(world) if world else 0})
def move(distance,axis=1):
 global pending
 base=p.get_actor_location()
 for v in [u.Vector(0,distance*axis,-90),u.Vector(distance*axis,0,-90)]:
  target=base+v
  if L.get_lab_navigation_path(p,target):
   assert L.inject_lab_ground_click(p,target,True);pending=target;return
 raise AssertionError('No navigation route')
def finish(error=''):
 r.update(status='failed' if error else 'recorded_pending_visual_review',error=error)
 (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 if error:u.log_error(error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,world,p,pending,lastframe,origin
 if busy:return
 busy=True
 try:
  assert time.monotonic()-started<130,'timeout '+state
  if state=='warm':
   if time.monotonic()-stamp<3:return
   level.editor_request_begin_play();stage('wait');return
  if not level.is_in_play_in_editor():return
  world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
  if not p:return
  t=u.GameplayStatics.get_time_seconds(world)
  if state=='wait':
   if time.monotonic()-stamp<7:return
   if variant=='Greystone':
    c=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter').generated_class())
    p.mesh.set_skeletal_mesh_asset(c.mesh.get_skeletal_mesh_asset())
    for i in range(c.mesh.get_num_materials()):p.mesh.set_material(i,c.mesh.get_material(i))
    p.mesh.set_anim_instance_class(u.load_asset('/Game/Blueprints/Player/Greystone_AnimBlueprint').generated_class())
   elif variant!='Rejected':p.mesh.set_anim_instance_class(u.load_asset('/Game/Characters/Rogue/Review/ABP_Sparrow'+variant).generated_class())
   p.get_controller().remove_attribute_debug_panel();p.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',650.)
   r['anim_class']=p.mesh.get_anim_instance().get_class().get_path_name();origin=t;stage('settle');return
  if state=='settle':
   if time.monotonic()-stamp<2:return
   origin=t;stage('idle');return
  if pending is not None:L.inject_lab_ground_click(p,pending,False);pending=None
  ai=p.mesh.get_anim_instance();m=p.character_movement
  if t-lastframe>=.049:
   name=f'frame_{len(r["frames"]):04d}.png';ok=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/name))
   r['frames'].append({'file':name,'t':t-origin,'ok':bool(ok)})
   r['samples'].append({'t':t-origin,'stage':state,'speed':p.get_velocity().length(),'position':vec(p.get_actor_location()),'acceleration':vec(m.get_current_acceleration()),'yaw':p.get_actor_rotation().yaw,'state':str(ai.get_bow_ground_state()) if isinstance(ai,u.UmbraOfficialBowAnimInstance) else 'Greystone','foot_l':vec(p.mesh.get_socket_location('foot_l')),'foot_r':vec(p.mesh.get_socket_location('foot_r'))})
   lastframe=t
  elapsed=time.monotonic()-stamp
  if state=='idle' and elapsed>1:move(1500);stage('long_move')
  elif state=='long_move' and elapsed>5:move(75);stage('short_move')
  elif state=='short_move' and elapsed>2.5:move(600,-1);stage('reverse')
  elif state=='reverse' and elapsed>3.5:
   assert any(x['speed']>400 for x in r['samples']),'route did not move'
   finish();return
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)

