"""PIE integration check; all mutations are confined to the unsaved play world."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/Boss'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
assert level.load_level('/Game/Maps/L_Prototype')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
capture=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,1000))
capture.tags=['BossSmokeCapture']
light=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-35,yaw=-45))
light.get_component_by_class(u.DirectionalLightComponent).set_intensity(8.)
lib=u.UmbraSkillEditorLibrary;report={'checks':[],'samples':[]};stage='start';started=time.monotonic();stamp=0;busy=False;done=False
shots=set();pending=None;capture_due=0
previous_attack=-1;attack_start_hits=0
def picture(label):
 global pending,capture_due
 if label in shots or pending:return
 target=b.get_actor_location();pos=target+u.Vector(1100,1400,350)
 cap.set_actor_location(pos,False,True);cap.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False)
 cc.capture_scene();pending=label;capture_due=now()+.15;shots.add(label)
def check(ok,label):
 assert ok,label
 report['checks'].append(label)
def hp(a):return lib.read_test_attribute(a,'Health')
def now():return u.GameplayStatics.get_time_seconds(world)
def setstage(s):
 global stage,stamp
 stage=s;stamp=now();report['stage']=s
def place(distance):
 pos=b.get_actor_location()+b.get_actor_forward_vector()*distance;pos.z=92
 p.set_actor_location(pos,False,True)
def finish(error=''):
 global done
 done=True;report.update(result='failed' if error else 'passed',error=error)
 (out/'combat-pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(cb)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def run():
 global stage,world,b,p,initial,breaks,hitbefore,home,sample_at,nextattack,cap,cc,rt,pending,previous_attack,attack_start_hits,protection_hp
 assert time.monotonic()-started<260,'timeout '+stage
 if stage=='start':level.editor_request_begin_play();stage='wait';return
 if stage=='wait':
  world=editor.get_game_world()
  if not world:return
  p=u.GameplayStatics.get_player_character(world,0)
  bs=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraTrollBoss)
  if not p or not bs:return
  if time.monotonic()-started<8:return
  check(len(bs)==1,'one combat boss in default map');b=bs[0];home=b.get_actor_location()
  cap=next(x for x in u.GameplayStatics.get_all_actors_of_class(world,u.SceneCapture2D) if 'BossSmokeCapture' in [str(t) for t in x.tags])
  cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
  rt=u.RenderingLibrary.create_render_target2d(world,1600,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
  cc.set_editor_properties(dict(texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,capture_every_frame=False,capture_on_movement=False,fov_angle=50.))
  pp=cc.get_editor_property('post_process_settings')
  for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-1.).items():pp.set_editor_property(k,v)
  cc.set_editor_property('post_process_settings',pp)
  check(len(b.get_editor_property('attacks'))==6,'six authored attack definitions')
  check(b.mesh.get_anim_instance() is not None,'boss animation blueprint initialized')
  for n,v in [('MaxHealth',100000.),('Health',100000.),('HealthRegen',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:lib.set_skill_test_attribute(p,n,v)
  initial=hp(p);sample_at=0;place(1000);setstage('chase');return
 t=now()-stamp;s=str(b.get_editor_property('boss_state'))
 current_attack=b.get_editor_property('active_attack')
 if current_attack!=previous_attack:
  if previous_attack>=0:
   attack=b.get_editor_property('attacks')[previous_attack]
   hits=b.get_editor_property('confirmed_hit_count')-attack_start_hits
   check(hits<=len(attack.windows),'single target hit at most once per strike: '+str(attack.id))
   report.setdefault('attack_hit_deltas',[]).append(dict(attack=str(attack.id),hits=hits))
  previous_attack=current_attack;attack_start_hits=b.get_editor_property('confirmed_hit_count')
 if pending and now()>=capture_due:
  u.RenderingLibrary.export_render_target(world,rt,str(out),'Combat_'+pending+'.png');pending=None
 if 'ATTACKING' in s:
  index=b.get_editor_property('active_attack')
  a=b.get_editor_property('attacks')[index];anim=b.mesh.get_anim_instance();montage=anim.get_current_active_montage()
  if montage and anim.montage_get_position(montage)>=a.windows[0].start+.05:picture(str(a.id))
 if 'EXPOSED' in s and stage=='exposed' and t>1.:picture('Exposed')
 if now()>=sample_at:
  sample_at=now()+.25
  report['samples'].append(dict(t=now(),stage=stage,state=s,attack=b.get_editor_property('active_attack'),counts=list(b.get_editor_property('attack_counts')),hits=b.get_editor_property('confirmed_hit_count'),player_hp=hp(p),boss_hp=hp(b),stance=b.get_editor_property('stance_damage'),pos=str(b.get_actor_location())))
 if stage=='chase':
  if (b.get_actor_location()-home).length()>100:
   check(True,'boss navigates toward player in default map');place(350);setstage('six_attacks');return
  assert t<25,'boss did not navigate toward player'
 elif stage=='six_attacks':
  # Selection starts at a common range. During a strike put the victim at its real swept volume
  # to verify every attack's delivery, rather than mistaking a legitimate dodge for broken damage.
  if 'ATTACKING' not in s:place(350)
  elif current_attack>=0:
   a=b.get_editor_property('attacks')[current_attack];anim=b.mesh.get_anim_instance();m=anim.get_current_active_montage()
   if m and a.windows[0].start-.1<=anim.montage_get_position(m)<=a.windows[-1].end:
    if a.stomp:point=b.mesh.get_socket_location(a.stomp_bone)
    else:
     club=b.get_editor_property('club');lo,hi=club.get_local_bounds();transform=club.get_world_transform()
     points=[u.MathLibrary.transform_location(transform,u.Vector((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z+(hi.z-lo.z)*i/6)) for i in range(7)]
     point=min(points,key=lambda x:x.z)
    point.z=92;p.set_actor_location(point,False,True)
  if all(x>0 for x in b.get_editor_property('attack_counts')) and len({a['attack'] for a in report.get('attack_hit_deltas',[]) if a['hits']>0})==6 and 'RECOVERY' in s:
   check(hp(p)<initial,'boss attacks settle real damage through GAS')
   check(b.get_editor_property('confirmed_hit_count')>0,'weapon or stomp produces confirmed hit')
   check(len({a['attack'] for a in report.get('attack_hit_deltas',[]) if a['hits']>0})==6,'all six attacks damage a victim inside their actual hit volumes')
   report['six_counts']=list(b.get_editor_property('attack_counts'))
   b.set_editor_property('stance_threshold',30.)
   lib.set_skill_test_attribute(p,'AttackPower',100.)
   place(200);nextattack=0;setstage('trigger_stance');return
  assert t<110,'six attacks did not complete'
 elif stage=='trigger_stance':
  if now()>=nextattack:
   lib.start_audio_test_attack(p,b);nextattack=now()+1.5
  if 'KNEELING' in s:
   check(b.get_editor_property('active_attack')==-1,'stance break cancels active attack')
   hitbefore=b.get_editor_property('confirmed_hit_count');breaks=b.get_editor_property('stance_break_count');setstage('kneel');return
  assert t<25,'player direct hit failed to break stance'
 elif stage=='kneel':
  check(b.get_editor_property('confirmed_hit_count')==hitbefore,'no boss damage during stance break') if t<.1 else None
  if 'EXPOSED' in s:setstage('exposed');return
 elif stage=='exposed':
  assert b.get_editor_property('confirmed_hit_count')==hitbefore,'damage continued during exposure'
  if 'GETTING_UP' in s:
   check(t>=3.5,'exposure holds approximately four seconds');setstage('getup');return
 elif stage=='getup':
  assert b.get_editor_property('confirmed_hit_count')==hitbefore,'damage continued during getup'
  if 'RECOVERY' in s:
   check(b.get_editor_property('stance_break_count')==breaks,'single break throughout kneel loop')
   b.set_editor_property('stance_threshold',1.)
   protection_hp=hp(b);place(200);lib.start_audio_test_attack(p,b);setstage('protected');return
 elif stage=='protected' and t>2.:
  check(b.get_editor_property('stance_break_count')==breaks,'get-up protection blocks immediate re-break')
  check(hp(b)<protection_hp,'get-up protection still permits health damage')
  p.set_actor_location(home+u.Vector(3500,0,-208),False,True);setstage('reset');return
 elif stage=='reset':
  if 'IDLE' in s:
   check(abs(hp(b)-lib.read_test_attribute(b,'MaxHealth'))<.1,'leash reset restores health')
   check(b.get_editor_property('stance_damage')==0,'leash reset clears stance')
   lib.apply_skill_audio_test_damage(b,100000.);setstage('death');return
  assert t<25,'boss failed to return home'
 elif stage=='death' and t>1.:
  check('DEAD' in s,'death is terminal')
  check(b.get_editor_property('active_attack')==-1,'death clears hit windows');finish()
def tick(dt):
 global busy
 if busy or done:return
 busy=True
 try:run()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
