"""Rendered prototype PIE checks; gameplay mutations never saved to the map."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'KnightSkeleton'
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector(0,0,300))
camera.set_actor_label('TemporaryValidationCamera')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'variants':[]};began=time.monotonic();world=p=e=cc=cam=None;stamp=0;index=-1;targets=[];origins={};sample={}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def attr(a,n):return L.read_test_attribute(a,n)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(err=''):
 global exit_started,exit_cb
 state.update(result='failed' if err else 'passed',error=err)
 (out/'pie.json').write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb)
 exit_started=time.monotonic();exit_cb=u.register_slate_post_tick_callback(close_editor)
def close_editor(dt):
 if level.is_in_play_in_editor() or time.monotonic()-exit_started<2:return
 u.unregister_slate_post_tick_callback(exit_cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
 global index,e,cc,sample
 index+=1
 if index>=len(targets):finish();return
 e=targets[index];cc=e.get_component_by_class(u.UmbraEnemyControlComponent)
 sample={'kind':e.get_actor_label().split('_')[1],'phases':[]};state['variants'].append(sample)
 origin=e.get_actor_location();cam.set_actor_location(origin+u.Vector(520,-650,330),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin+u.Vector(0,0,20)),False)
 p.set_actor_location(origin+u.Vector(650,0,10),False,True)
 sample['start']=str(origin);sample['head_idle']=e.mesh.get_socket_location('head').z
 sample['max_health']=attr(e,'MaxHealth');sample['toughness']=attr(e,'Toughness')
 check(e.mesh.does_socket_exist(str(e.equipped_weapon.get_attach_socket_name())),sample['kind']+' weapon socket exists')
 check(isinstance(e.mesh.get_anim_instance(),u.UmbraEnemyRecoveryAnimInstance),sample['kind']+' recovery animation active')
 stage('idle')
def tick(dt):
 global world,p,cam,targets
 try:
  assert time.monotonic()-began<300,'timeout '+state['stage']
  s=state['stage']
  if s=='start':
   if time.monotonic()-began<4:return
   level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   all_enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   formations=[a for a in all_enemies if a.get_actor_label().startswith('Formation_')]
   check(len(formations)==36,'36 formation enemies loaded from saved prototype map')
   for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']:
    group=[a for a in formations if a.get_actor_label().startswith('Formation_'+key+'_')]
    check(len(group)==9,key+' has nine actors')
    for a in group:
     check(not a.get_editor_property('ai_behavior_enabled'),a.get_actor_label()+' AI disabled')
     check(abs(a.get_actor_scale3d().x-(1.2 if 'Elite' in key else 1.))<.01,a.get_actor_label()+' correct scale')
     check(abs(attr(a,'MaxToughness')-(attr(a,'MaxHealth') if 'Elite' in key else 0.))<.1,a.get_actor_label()+' correct extra health capacity')
     origins[a.get_name()]=a.get_actor_location()
    targets.append(next(a for a in group if a.get_actor_label().endswith('R3C2')))
   for a in all_enemies:a.set_editor_property('ai_behavior_enabled',False)
   for n,v in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(p,n,v)
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='TemporaryValidationCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.)
   next_target();return
  t=now()-stamp;phase=str(cc.state).split('.')[-1].split(':')[0]
  if not sample['phases'] or sample['phases'][-1]!=phase:sample['phases'].append(phase)
  if s=='idle' and t>2.:
   check((e.get_actor_location()-origins[e.get_name()]).length()<10,sample['kind']+' passive stays put')
   shot(sample['kind']+'-idle')
   if 'Elite' in sample['kind']:
    cc.knockdown(.8);check(not cc.is_controlled(),sample['kind']+' intact layer prevents control')
    L.set_skill_test_attribute(e,'Toughness',0.)
   cc.knockdown(.8);check(cc.is_controlled(),sample['kind']+' unprotected knockdown starts');stage('down');return
  if s=='down':
   if 'DOWNED' in phase and not sample.get('downshot'):
    sample['downshot']=True;sample['head_down']=e.mesh.get_socket_location('head').z;shot(sample['kind']+'-downed')
   if t>5.7:
    check(not cc.is_controlled(),sample['kind']+' knockdown get-up completes')
    check('DOWNED' in sample['phases'] and 'GETTING_UP' in sample['phases'],sample['kind']+' downed and get-up phases observed')
    check(e.mesh.get_socket_location('head').z>sample['head_down']+40,sample['kind']+' head rises from ground')
    cc.launch(u.Vector(80,0,850));stage('air');return
  if s=='air':
   if t>.35 and not sample.get('airshot'):
    sample['airshot']=True;shot(sample['kind']+'-airborne');check(e.get_actor_location().z>origins[e.get_name()].z+80,sample['kind']+' actual airborne capsule')
   if t>7.5:
    check('LANDING' in sample['phases'] and not cc.is_controlled(),sample['kind']+' airborne landing get-up completes')
    p.set_actor_location(e.get_actor_location()+u.Vector(600,0,10),False,True);sample['hp_before']=attr(p,'Health');e.set_editor_property('ai_behavior_enabled',True);stage('attack');return
  if s=='attack':
   if e.mesh.get_anim_instance().get_current_active_montage() and not sample.get('attackshot'):sample['attackshot']=True;shot(sample['kind']+'-attack')
   if t>8.:
    sample['hp_after']=attr(p,'Health');sample['repaths']=e.get_controller().repath_count
    check(sample['hp_after']<sample['hp_before'],sample['kind']+' AI pursues and deals GAS damage')
    check(sample['repaths']>0,sample['kind']+' navigation requested')
    e.set_editor_property('ai_behavior_enabled',False);cc.knockdown(.8);stage('deathwait');return
  if s=='deathwait' and 'DOWNED' in phase:L.set_skill_test_attribute(e,'Health',0.);stage('death');return
  if s=='death' and t>1.:
   check(not cc.is_controlled() and e.mesh.get_editor_property('pause_anims'),sample['kind']+' prone death terminal')
   next_target()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)

