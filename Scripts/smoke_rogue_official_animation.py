"""Real-input Rogue low-bow loop. No stat, cooldown, invulnerability or damage overrides."""
import unreal as u,json,time,traceback,os
from pathlib import Path
fps=int(os.environ.get('UMBRA_ROGUE_FPS','0'))
capture_root=os.environ.get('UMBRA_ROGUE_CAPTURE_ROOT','RogueOfficialV2')
out=Path(u.Paths.project_saved_dir()).resolve()/capture_root/('Gameplay' if not fps else f'Gameplay{fps}');out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'frames':[],'samples':[],'checks':[],'input':'EnhancedInput PrimaryAction injected through existing controller','attribute_overrides':False,'audio_audition':False}
state='warm';started=stamp=time.monotonic();busy=False;world=p=pc=target=None;lastframe=-1;recordstart=None;release_click=None;attack_start=None;arrows_seen=set();case_start_ids=set();move_dest=None

def vec(v):return [v.x,v.y,v.z]
def stage(s):
 global state,stamp
 state=s;stamp=time.monotonic();r.setdefault('stages',[]).append({'stage':s,'t':u.GameplayStatics.get_time_seconds(world) if world else 0})
def click(v):
 global release_click
 assert L.inject_lab_ground_click(p,v,True),'input rejected'
 release_click=v

def destination():
 base=p.get_actor_location()
 distance=320
 for d in [u.Vector(0,distance,0),u.Vector(distance,0,0),u.Vector(0,-distance,0),u.Vector(-distance,0,0)]:
  point=base+d;point.z-=90
  if L.get_lab_navigation_path(p,point):return point
 raise AssertionError('No nearby normal movement path')

def finish(error=''):
 r.update(status='failed' if error else 'recorded_pending_visual_review',error=error)
 (out/'evidence.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if error:u.log_error(error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()

def tick(dt):
 global busy,world,p,pc,target,lastframe,recordstart,release_click,attack_start,case_start_ids,move_dest
 if busy:return
 busy=True
 try:
  assert time.monotonic()-started<150,'timeout '+state
  if state=='warm':
   if time.monotonic()-stamp<3:return
   level.editor_request_begin_play();stage('wait');return
  if not level.is_in_play_in_editor():return
  world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
  if not p:return
  pc=p.get_controller();t=u.GameplayStatics.get_time_seconds(world);ai=p.mesh.get_anim_instance()
  if state=='wait':
   if time.monotonic()-stamp<8:return
   assert isinstance(ai,u.UmbraOfficialBowAnimInstance),'wrong anim class '+str(ai)
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0',pc)
   if fps:u.SystemLibrary.execute_console_command(world,f't.MaxFPS {fps}',pc)
   r['fps_limit']=fps
   items=list(p.player_state.get_inventory_component().get_snapshot().items)
   bow=next(i for i in items if str(i.definition.definition_id)=='Rogue.StarterBow')
   assert p.player_state.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,bow.instance_id)==u.UmbraTransferResult.SUCCESS
   pc.remove_attribute_debug_panel()
   p.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',650.)
   targets=[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if L.read_test_attribute(e,'Health')>0]
   assert targets,'no normal enemies'
   target=min(targets,key=lambda a:(a.get_actor_location()-p.get_actor_location()).length())
   r['initial']={'player':vec(p.get_actor_location()),'target':vec(target.get_actor_location()),'target_hp':L.read_test_attribute(target,'Health'),'mesh':p.mesh.get_skeletal_mesh_asset().get_path_name()}
   recordstart=t;stage('idle');return
  if release_click is not None:
   L.inject_lab_ground_click(p,release_click,False);release_click=None
  arrows=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow)
  assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraDirectionalSkillEffect),'bow spawned directional area damage actor'
  arrows_seen.update(a.get_name() for a in arrows)
  montage=ai.get_current_active_montage()
  if t-lastframe>=.045:
   r.setdefault('health_samples',[]).append({'t':t-recordstart,'target_health':L.read_test_attribute(target,'Health'),'arrows_seen':len(arrows_seen)})
   name=f'frame_{len(r["frames"]):04d}.png';ok=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/name))
   r['frames'].append({'file':name,'t':t-recordstart,'ok':bool(ok)})
   r['samples'].append({'t':t-recordstart,'stage':state,'pose':str(ai.bow_pose),'position':vec(p.get_actor_location()),'speed':p.get_velocity().length(),'graph_speed':ai.get_editor_property('Speed'),'start_stop_rate':ai.start_stop_play_rate,'yaw':p.get_actor_rotation().yaw,'states':[str(ai.get_bow_ground_state())],'foot_l':vec(p.mesh.get_socket_location('foot_l')),'foot_r':vec(p.mesh.get_socket_location('foot_r')),'layered':ai.layer_bow_attack,'hand_l':vec(p.mesh.get_socket_location('hand_l')),'hand_r':vec(p.mesh.get_socket_location('hand_r')),'muzzle':vec(p.mesh.get_socket_location('BowEmitterSocket')),'montage_position':ai.montage_get_position(montage) if montage else None,'arrows':[{'name':a.get_name(),'position':vec(a.get_actor_location())} for a in arrows]})
   lastframe=t
  elapsed=time.monotonic()-stamp
  assert elapsed<12,'stage stalled: '+state
  if state=='idle' and elapsed>1:
   move_dest=destination();click(move_dest);stage('move')
  elif state=='move' and elapsed>1.7:
   r['checks'].append('normal ground click moved' if any(x['speed']>50 for x in r['samples']) else 'FAILED no movement')
   click(target.get_actor_location());stage('await_shot')
  elif state=='await_shot' and montage:
   attack_start=t;stage('shot')
  elif state=='shot' and t-attack_start>1.04:
   assert arrows_seen,'no physical arrow observed'
   r['checks'].append('normal target click produced physical arrow')
   click(destination());stage('move_after')
  elif state=='move_after' and elapsed>1.6:
   case_start_ids=set(arrows_seen);click(target.get_actor_location());stage('await_cancel_before')
  elif state=='await_cancel_before' and montage:
   attack_start=t;stage('cancel_before')
  elif state=='cancel_before' and t-attack_start>.10:
   click(destination());stage('verify_cancel_before')
  elif state=='verify_cancel_before' and elapsed>1.3:
   assert arrows_seen==case_start_ids,'arrow released after windup movement cancel'
   r['checks'].append('movement before release produced no new arrow')
   click(target.get_actor_location());stage('await_cancel_after')
  elif state=='await_cancel_after' and montage:
   case_start_ids=set(arrows_seen);attack_start=t;stage('cancel_after')
  elif state=='cancel_after' and arrows_seen!=case_start_ids:
   click(destination());stage('final_move')
  elif state=='final_move' and elapsed>1.6:
   r['checks'].append('released arrow followed by normal movement input')
   point=p.get_actor_location()+u.Vector(0,-320,-90)
   assert L.get_lab_navigation_path(p,point)
   click(point);stage('reverse_move')
  elif state=='reverse_move' and elapsed>1.8:
   point=p.get_actor_location()+u.Vector(0,75,-90)
   assert L.get_lab_navigation_path(p,point)
   click(point);stage('short_step')
  elif state=='short_step' and elapsed>1.2:
   visited={s for x in r['samples'] for s in x['states']}
   required={'Idle','JogStart','Run','JogStop'}
   if os.environ.get('UMBRA_ROGUE_SPLIT_LOCOMOTION_CHECKS')=='1':
    # The restored start lasts about .6s; a 320cm click can stop before reaching Run.
    # Require the independently recorded long route instead of forcing a shorter start for this test.
    route=Path(u.Paths.project_saved_dir()).resolve()/'RogueOfficialBaseline/CalibratedTravel/evidence.json'
    long_route=json.loads(route.read_text(encoding='utf8'))
    assert long_route['status']=='recorded_pending_visual_review' and any(x['state']=='Run' and x['speed']>400 for x in long_route['samples'])
    required.remove('Run');r['long_route_evidence']=str(route)
   assert required<=visited,str(visited)
   r['checks'].append('ground state coverage verified; reverse and short click recorded')
   finish();return
  assert L.read_test_attribute(p,'Health')>0,'player died normally during capture'
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_slate_post_tick_callback(tick)


