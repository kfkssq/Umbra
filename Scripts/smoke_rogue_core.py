"""Core bow regression: real GAS casts plus existing Enhanced Input mode/click path."""
import unreal as u,time,json,traceback,os
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueCore'/os.environ.get('UMBRA_CORE_TAKE','Take01');out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
names=['five','speed2','penetrating','cancel_before','cancel_after','spam','switch','empty']
if os.environ.get('UMBRA_CORE_CASES'):names=os.environ['UMBRA_CORE_CASES'].split(',')
r={'cases':[],'frames':[],'checks':[],'audio':False,'fixtures':'Each case starts at 100 resource; empty at 0. AttackSpeed 1 or 2. No cooldown, damage or invulnerability overrides.'}
r['fixture_resource']=float(os.environ.get('UMBRA_CORE_RESOURCE','100'))
state='boot';start=time.monotonic();stamp=0.;idx=0;last=-1.;p=world=pc=target=None;c=None;busy=False
level.editor_request_begin_play()
def check(b,s):
 assert b,s
 r['checks'].append(s)
def finish(error=''):
 global state,stamp
 r['error']=error;(out/'evidence.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if p:L.rogue_core_test_input(p,-1);L.set_lab_hardware_input_enabled(p,True)
 level.editor_request_end_play();state='exit';stamp=time.monotonic()
def tick(dt):
 global state,stamp,idx,last,p,world,pc,target,c,busy
 if busy:return
 busy=True
 try:
  if state=='exit':
   if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-start<200,'timeout '+state
  if not level.is_in_play_in_editor():return
  world=ed.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
  if not p:return
  t=u.GameplayStatics.get_time_seconds(world)
  if state=='boot':
   if time.monotonic()-start<15:return
   pc=p.get_controller();L.set_lab_hardware_input_enabled(p,False)
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter));target=enemies[0]
   for i,a in enumerate(enemies):a.set_actor_location(p.get_actor_location()+u.Vector(0,650,0) if i==0 else p.get_actor_location()+u.Vector(4000+i*200,0,0),False,True)
   state='setup'
  if state=='setup':
   if idx==len(names):finish();return
   name=names[idx];L.interrupt_skill_test(p,False)
   check(L.rogue_core_test_input(p,-1),'reset test intent')
   if pc.is_character_menu_open():pc.toggle_character_menu()
   enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter))
   target=max(enemies,key=lambda a:L.read_test_attribute(a,'Health'))
   for i,a in enumerate(enemies):a.set_actor_location(p.get_actor_location()+(u.Vector(0,650,0) if a==target else u.Vector(4000+i*200,0,0)),False,True)
   check(L.set_skill_test_attribute(p,'Resource',0. if name=='empty' else float(os.environ.get('UMBRA_CORE_RESOURCE','100'))),'resource fixture '+name)
   check(L.set_skill_test_attribute(p,'AttackSpeed',2. if name=='speed2' else 1.),'speed fixture '+name)
   check(L.configure_element_school_test(p,0,-1),'neutral')
   c=dict(name=name,start=t,resources=[],mode_before=pc.skill_targeting.is_wave_attack_mode());r['cases'].append(c);stamp=t;state='ready'
  if state in ['ready','run'] and t-last>.065:
   f='frame_%05d.png'%len(r['frames']);LHS=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/f));r['frames'].append(dict(file=f,t=t,case=idx,ok=bool(LHS)));last=t
  c['resources'].append([t,L.read_test_attribute(p,'Resource')])
  if state=='ready' and t-stamp>1:
   c['cast']=t;c['resource_before']=L.read_test_attribute(p,'Resource')
   if c['name'] in ['spam','switch']:
    check(L.rogue_core_test_input(p,0),'select quick mode')
    c['mode_key']=1 if c['mode_before'] else 0
   else:
    accepted=L.activate_sparrow_test_skill(p,1 if c['name']=='penetrating' else 0,target.get_actor_location()-u.Vector(0,0,90))
    check(accepted==(c['name']!='empty'),'cast accepted '+c['name'])
    if c['name']=='cancel_before':L.interrupt_skill_test(p,False)
   state='run';return
  if state=='run':
   e=t-c['cast'];name=c['name']
   if name=='cancel_after' and e>.18 and not c.get('cancelled'):L.interrupt_skill_test(p,True);c['cancelled']=t
   if name in ['spam','switch']:
    if e>.3 and not c.get('mode_verified'):check(pc.skill_targeting.is_wave_attack_mode(),'mode enabled '+name);c['mode_verified']=True
    if e>.32 and not c.get('mode_image'):
     u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'-mode.png')).resolve().as_posix()+'" -nosuffix');c['mode_image']=True
    if name=='switch' and e>1.8 and not c.get('switched'):
     L.rogue_core_test_input(p,1);c['switched']=t
    if e>.4 and e<4.2 and t-c.get('last_input',0)>.13:
     L.rogue_core_test_input(p,2,target);c['last_input']=t
   if e>(7 if name=='spam' else 5):
    L.rogue_core_test_input(p,-1)
    L.interrupt_skill_test(p,False)
    # Mode selection clears the auto-attack intent without touching the current montage.

    c['resource_after']=L.read_test_attribute(p,'Resource');idx+=1;state='settle';stamp=t
  if state=='settle' and t-stamp>.5:
   state='setup'
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
