"""Default-map PIE: six attacks, chase, manual kneel, return and reacquire; no damage."""
import unreal as u,time,json,traceback,sys
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/Boss'
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from cave_troll_geometry import vertices as mesh_vertices
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
assert level.load_level('/Game/Maps/L_Prototype')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
capture=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,1000));capture.tags=['BehaviorRepairCapture']
light=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-40,yaw=130));light.get_component_by_class(u.DirectionalLightComponent).set_intensity(8.)
lib=u.UmbraSkillEditorLibrary
report={'checks':[],'states':[],'weapon_min_world_z_by_state':{}};stage='start';started=time.monotonic();busy=False;done=False
shots=set();pending=None;capture_due=0.
def picture(label):
 global pending,capture_due
 if label in shots or pending:return
 target=b.get_actor_location()+u.Vector(0,0,-80)
 pos=target+b.get_actor_forward_vector()*1450+b.get_actor_right_vector()*650+u.Vector(0,0,280)
 cap.set_actor_location(pos,False,True);cap.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False)
 cc.capture_scene();pending=label;capture_due=now()+.15;shots.add(label)
def check(ok,label):
 assert ok,label
 report['checks'].append(label)
def hp(a):return lib.read_test_attribute(a,'Health')
def now():return u.GameplayStatics.get_time_seconds(world)
def transition(s):
 global stage,stamp
 stage=s;stamp=now()
def place(distance):
 pos=b.get_actor_location()+b.get_actor_forward_vector()*distance;pos.z=92
 p.set_actor_location(pos,False,True)
def finish(error=''):
 global done
 done=True;report.update(result='failed' if error else 'passed',stage=stage,error=error)
 (out/'behavior-pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def run():
 global stage,world,b,p,home,initial_player,initial_boss,last_state,stamp,breaks,saw_return,initial_counts,turn_test,turn_seen,turn_origin,cap,cc,rt,pending,club,club_points
 assert time.monotonic()-started<210,'timeout '+stage
 if stage=='start':level.editor_request_begin_play();stage='wait';return
 if stage=='wait':
  world=editor.get_game_world()
  if not world:return
  p=u.GameplayStatics.get_player_character(world,0)
  bosses=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraTrollBoss)
  if not p or not bosses or time.monotonic()-started<8:return
  check(len(bosses)==1,'one boss in default map');b=bosses[0];home=b.get_actor_location()
  club=b.get_editor_property('club');club_points=[(v.x,v.y,v.z) for v in mesh_vertices(club.static_mesh)]
  cap=u.GameplayStatics.get_all_actors_with_tag(world,'BehaviorRepairCapture')[0];cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
  rt=u.RenderingLibrary.create_render_target2d(world,1400,1100,u.TextureRenderTargetFormat.RTF_RGBA8)
  cc.set_editor_properties(dict(texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,capture_every_frame=False,capture_on_movement=False,fov_angle=40.))
  pp=cc.get_editor_property('post_process_settings')
  for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-1.).items():pp.set_editor_property(k,v)
  cc.set_editor_property('post_process_settings',pp)
  check(b.get_editor_property('behavior_test_only') and b.get_editor_property('ai_behavior_enabled'),'behavior review enabled with AI active')
  check(len(b.get_editor_property('attacks'))==6 and b.mesh.get_anim_instance() is not None,'six attacks and live animation blueprint')
  check(len(b.get_editor_property('turns'))==5,'five authored turn animations')
  # Isolate this encounter from unrelated default-map enemies; PIE only, never saved.
  for enemy in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):
   if enemy!=b:enemy.set_editor_property('ai_behavior_enabled',False)
  initial_player=hp(p);initial_boss=hp(b);last_state=''
  lib.apply_skill_audio_test_damage(b,100.)
  check(hp(b)==initial_boss,'legacy incoming damage leaves boss health unchanged')
  place(1100);transition('chase');return
 s=str(b.get_editor_property('boss_state'));t=now()-stamp
 wt=club.get_world_transform();q=wt.rotation;n=u.Quat(-q.x,-q.y,-q.z,q.w)*u.Quat(0,0,1,0)*q;scale=wt.scale3d
 height=wt.translation.z+min(x*scale.x*n.x+y*scale.y*n.y+z*scale.z*n.z for x,y,z in club_points)
 report['weapon_min_world_z_by_state'][s]=min(height,report['weapon_min_world_z_by_state'].get(s,1e9))
 if pending and now()>=capture_due:
  u.RenderingLibrary.export_render_target(world,rt,str(out),'RepairLive_'+pending+'.png');pending=None
 if stage=='turn_wait' and turn_seen and t>1.:picture('Turn'+str(turn_test))
 if stage=='exposed' and t>1.:picture('Kneel')
 if stage=='getup' and t>2.:picture('Getup')
 if stage=='attacks' and 'ATTACKING' in s:
  ai=b.get_editor_property('active_attack');animation=b.mesh.get_anim_instance();montage=animation.get_current_active_montage()
  if ai>=0 and montage and animation.montage_get_position(montage)>1.8:picture(str(b.get_editor_property('attacks')[ai].id))
 if s!=last_state:report['states'].append(dict(time=now(),state=s,stage=stage));last_state=s
 assert hp(b)==initial_boss,'boss health changed'
 assert hp(p)==initial_player,'player health changed'
 assert b.get_editor_property('confirmed_hit_count')==0,'boss delivered damage'
 if stage=='chase':
  if (b.get_actor_location()-home).length()>100:
   check(True,'boss navigates toward player')
   turn_test=0;turn_seen=False;turn_origin=b.get_actor_rotation().yaw;transition('turn_setup')
  assert t<30,'chase did not move'
 elif stage=='turn_setup':
  turn_origin=b.get_actor_rotation().yaw
  yaw=turn_origin+[-45,45,-90,90,-180][turn_test]
  direction=u.MathLibrary.get_forward_vector(u.Rotator(yaw=yaw));pos=b.get_actor_location()+direction*900;pos.z=92
  p.set_actor_location(pos,False,True);turn_seen=False;transition('turn_wait')
 elif stage=='turn_wait':
  if 'TURNING_IN_PLACE' in s or 'TURNINGINPLACE' in s:
   check(b.get_editor_property('active_turn')==turn_test,'selected intended turn clip '+str(turn_test)) if not turn_seen else None
   turn_seen=True
  elif turn_seen:
   delta=(b.get_actor_rotation().yaw-turn_origin+180)%360-180
   expected=[-45,45,-90,90,-180][turn_test]
   check(abs((delta-expected+180)%360-180)<2,'actor follows authored root turn '+str(turn_test))
   turn_test+=1
   if turn_test==5:
    place(350);transition('attacks')
   else:transition('turn_setup')
  assert t<12,'turn clip did not complete'
 elif stage=='attacks':
  if 'ATTACKING' not in s:
   counts=list(b.get_editor_property('attack_counts'))
   # Rear counter is intentionally selected from behind, after the five frontal attacks.
   place(-350 if all(counts[i]>0 for i in [0,1,2,3,5]) and counts[4]==0 else 350)
  if all(n>0 for n in b.get_editor_property('attack_counts')) and 'ATTACKING' in s:
   check(True,'all six attacks selected by AI')
   report['attack_counts']=list(b.get_editor_property('attack_counts'))
   check(b.trigger_test_stance_break(),'test stance break interrupts active attack')
   check(b.get_editor_property('active_attack')==-1,'kneel cancels active attack')
   breaks=b.get_editor_property('stance_break_count');transition('kneel')
 elif stage=='kneel':
  if 'EXPOSED' in s:
   check(not b.trigger_test_stance_break(),'kneel cannot be retriggered');transition('exposed')
  assert t<10,'kneel start stuck'
 elif stage=='exposed':
  if 'GETTING_UP' in s:
   check(t>=3.7,'kneel loop holds for configured four seconds');transition('getup')
  assert t<7,'kneel loop stuck'
 elif stage=='getup':
  if 'RECOVERY' in s:
   check(b.get_editor_property('stance_break_count')==breaks,'one kneel chain completes')
   initial_counts=sum(b.get_editor_property('attack_counts'));place(350);transition('resume')
  assert t<10,'getup stuck'
 elif stage=='resume':
  if sum(b.get_editor_property('attack_counts'))>initial_counts:
   check(True,'boss resumes attack selection after getting up')
   p.set_actor_location(home+u.Vector(3500,0,-208),False,True);saw_return=False;transition('return')
  assert t<15,'AI did not resume'
 elif stage=='return':
  if 'RETURNING' in s:saw_return=True
  if saw_return and 'IDLE' in s:
   check((b.get_actor_location()-home).length()<110,'boss returns home without teleport')
   place(900);transition('reacquire')
  assert t<30,'return home stuck'
 elif stage=='reacquire':
  if 'ALERT' in s:
   check(True,'boss reacquires player after reset')
   check(hp(b)==initial_boss and hp(p)==initial_player,'both health values unchanged throughout AI test')
   check(min(report['weapon_min_world_z_by_state'].values())>=-5.,'actual weapon surface stays above flat floor through live transitions')
   finish()
  assert t<12,'reacquire stuck'
def tick(dt):
 global busy
 if busy or done:return
 busy=True
 try:run()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_slate_post_tick_callback(tick)
