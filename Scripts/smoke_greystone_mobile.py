"""Rendered PIE, Enhanced Input movement/pointer injection (not physical keyboard/mouse).
Fixtures: PrepareSkillTest disables enemy AI/movement, sets target HP 10000,
player resource 100, regen/crit zero; speed/positions/branch choice are PIE-only.
No cooldown, invulnerability, formal cost or animation asset overrides.
"""
import unreal as u,os,json,time,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneMobileCombat'/os.environ.get('UMBRA_WAVE_TAKE','Take01');out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary;S=u.UmbraSurvivalTestLibrary;B=u.UmbraSparrowBaselineLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
allcases=[('move1',1),('move2',2),('move4',4),('move8',8),('stand1',1),('stand2',2),('stand4',4),('stand8',8),('lowfps',8),('same',4),('switch',1),('cancel_before',1),('cancel_after',1),('range',2),('near',2),('wall',2),('moving_target',4),('snapshot',1),('mode',2),('stun',2),('spread',2),('target_death',2),('player_death',2)]
selected=os.environ.get('UMBRA_WAVE_CASES','move1,move8').split(',');cases=[x for x in allcases if x[0] in selected]
cases=[(n,8 if n=='target_death' else s) for n,s in cases]
if 'stun_tag' in selected:cases.insert(0,('stun_tag',2))
for n in ['fast_cancel_before','fast_cancel_after']:
 if n in selected:cases.insert(0,(n,8))
stun_tag=u.GameplayTagContainer();stun_tag.import_text('(GameplayTags=((TagName="State.Stunned")))')
r={'input':'Enhanced Input pointer/movement; skill mode uses existing handler','audio':False,'fixture':__doc__,'cases':[],'frames':[],'errors':[],'cost':d.resource_cost,'cooldown_seconds':d.cooldown_seconds,'cooldown_override':u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')}
state='boot';started=time.monotonic();stamp=0.;lastframe=0.;p=None;busy=False;case=None;wall=None;pending_up=None;world=None
level.editor_request_begin_play()
def vec(v):return [v.x,v.y,v.z]
def click(pos):
 global pending_up
 assert L.inject_lab_ground_click(p,pos,True);pending_up=pos
def finish(error=''):
 global state,stamp
 if error:r['errors'].append(error)
 if p:L.inject_movement_test_input(p,u.Vector2D());L.set_lab_hardware_input_enabled(p,True)
 (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 level.editor_request_end_play();state='exit';stamp=time.monotonic()
def tick(dt):
 global state,stamp,lastframe,p,busy,case,wall,pending_up,world
 if busy:return
 busy=True
 try:
  if state=='exit':
   if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-started<360,'timeout '+state
  if not level.is_in_play_in_editor():return
  world=ed.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
  if not p:return
  t=u.GameplayStatics.get_time_seconds(world)
  if state=='boot':
   if time.monotonic()-started<14:return
   pc=p.get_controller()
   if pc.is_character_menu_open():pc.toggle_character_menu()
   L.set_lab_hardware_input_enabled(p,False);r['origin']=vec(p.get_actor_location());state='setup'
  if pending_up is not None:L.inject_lab_ground_click(p,pending_up,False);pending_up=None
  if state=='setup':
   if not cases:finish();return
   name,speed=cases.pop(0)
   L.interrupt_skill_test(p,False);L.rogue_core_test_input(p,-1);L.inject_movement_test_input(p,u.Vector2D())
   if wall:wall.destroy_actor();wall=None
   p.set_actor_location(u.Vector(*r['origin']),False,True)
   target=L.prepare_skill_test(world);assert target
   enemies=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if a!=target]
   other=enemies[0];target.set_actor_location(p.get_actor_location()+u.Vector(0,650,0),False,True);other.set_actor_location(p.get_actor_location()+u.Vector(350,650,0),False,True)
   assert L.set_skill_test_attribute(p,'AttackSpeed',speed)
   progress=p.player_state.get_progression_component();progress.reset_skill_branches('BreachSlash')
   if name=='spread':
    progress.upgrade_branch('BreachSlash',4);assert progress.get_skill_branches('BreachSlash').mutation==4
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS '+('15' if name=='lowfps' else '60'))
   case={'name':name,'speed':speed,'start':t,'target':target.get_name(),'other':other.get_name(),'samples':[],'events':[],'spawns':[]};r['cases'].append(case)
   case['_target']=target;case['_other']=other;case['_seen']=set();stamp=t;state='ready'
  target=case['_target'];other=case['_other']
  if state=='ready' and t-stamp>.8:
   assert L.rogue_core_test_input(p,0);click(target.get_actor_location());case['cast']=t;case['events'].append(['attack',t,target.get_name()]);state='run'
  if state=='run':
   e=t-case['cast'];name=case['name']
   if name.startswith('move'):
    axis=u.Vector2D(0,1) if .5<e<1.3 else u.Vector2D(0,-1) if 1.7<e<2.5 else u.Vector2D(1,0) if 2.9<e<3.7 else u.Vector2D(-1,0) if 4.1<e<4.9 else u.Vector2D(1,0) if 5.2<e<5.4 else u.Vector2D()
    L.inject_movement_test_input(p,axis)
   def event(key,when,fn):
    if e>when and not case.get(key):fn();case[key]=t;case['events'].append([key,t])
   if name=='same' and .2<e<4 and t-case.get('repeat',0)>.18:click(target.get_actor_location());case['repeat']=t;case['events'].append(['repeat',t])
   if name=='switch':event('switch',.2,lambda:click(other.get_actor_location()))
   if 'cancel' in name:event('cancel',.12 if name.endswith('before') else .28 if name.startswith('fast') else .8,lambda:click(p.get_actor_location()+u.Vector(100,0,-90)))
   if name=='range':
    event('boundary',.8,lambda:target.set_actor_location(p.get_actor_location()+u.Vector(0,1490,0),False,True))
    event('outside',2.,lambda:target.set_actor_location(p.get_actor_location()+u.Vector(0,1650,0),False,True))
    event('return',3.5,lambda:target.set_actor_location(p.get_actor_location()+u.Vector(0,650,0),False,True))
   if name=='near':event('near',.2,lambda:target.set_actor_location(p.get_actor_location()+u.Vector(0,130,0),False,True))
   if name=='moving_target':target.set_actor_location(u.Vector(r['origin'][0]+math.sin(e*2)*240,r['origin'][1]+650,r['origin'][2]),False,True)
   if name=='wall' and e>.15 and not case.get('wall'):
    wall=L.spawn_skill_test_wall(p);assert wall;wall.set_actor_location(p.get_actor_location()+u.Vector(0,300,0),False,True);wall.set_actor_scale3d(u.Vector(5,.02,3));case['wall']=t;case['events'].append(['wall',t])
   if name=='wall' and e>3.5 and wall:wall.destroy_actor();wall=None;case['events'].append(['wall_removed',t])
   if name=='snapshot':event('speed_changed',.2,lambda:L.set_skill_test_attribute(p,'AttackSpeed',8))
   if name=='mode':
    event('mode_off',.12,lambda:L.rogue_core_test_input(p,0));event('mode_on',.24,lambda:L.rogue_core_test_input(p,0));event('reclick',.4,lambda:click(target.get_actor_location()))
   if name=='stun':event('thermal_control',.2,lambda:(L.apply_elemental_status_test_hit(other,p,1.,3),L.apply_elemental_status_test_hit(other,p,1.,5)))
   if name=='stun_tag':
    event('injected_stun_tag',.2,lambda:u.AbilitySystemLibrary.add_loose_gameplay_tags(p,stun_tag))
    event('removed_stun_tag',1.3,lambda:u.AbilitySystemLibrary.remove_loose_gameplay_tags(p,stun_tag))
   if name=='target_death':event('lethal_target_fixture',.2,lambda:L.set_skill_test_attribute(target,'Health',1.))
   if name=='target_death' and L.read_test_attribute(target,'Health')<=0 and not case.get('actual_death'):
    case['actual_death']=t;case['events'].append(['actual_target_killed',t])
   if name=='player_death':event('player_lethal_damage',.2,lambda:L.apply_skill_audio_test_damage(p,100000.))
   if e>(20. if name=='target_death' and not case.get('actual_death') else 6.2):
    L.inject_movement_test_input(p,u.Vector2D());click(p.get_actor_location()+u.Vector(100,0,-90));case['events'].append(['end_ground',t]);state='settle';stamp=t
  if state in ['ready','run','settle']:
   a=p.mesh.get_anim_instance();m=a.get_current_active_montage();actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile)
   for actor in actors:
    if actor.get_name() not in case['_seen']:case['_seen'].add(actor.get_name());case['spawns'].append({'name':actor.get_name(),'t':t,'position':vec(actor.get_actor_location()),'yaw':actor.get_actor_rotation().yaw})
   s={'t':t,'position':vec(p.get_actor_location()),'velocity':vec(p.get_velocity()),'yaw':p.get_actor_rotation().yaw,'resource':L.read_test_attribute(p,'Resource'),'health':L.read_test_attribute(p,'Health'),'target_health':L.read_test_attribute(target,'Health'),'montage':m.get_name() if m else '', 'weight':S.read_evade_montage_weight(p,m) if m else 0,'source':a.montage_get_position(m) if m else 0,'ground':B.read_ground_playback(a),'pose_flow':B.read_mobile_pose_flow(a),'projectiles':len(actors)}
   for side in ['left','right']:s[side+'_foot_component']=vec(p.mesh.get_socket_transform('foot_l' if side=='left' else 'foot_r',u.RelativeTransformSpace.RTS_COMPONENT).translation)
   s['target_shield']=L.read_test_attribute(target,'Shield');s['target_toughness']=L.read_test_attribute(target,'Toughness')
   case['samples'].append(s)
   if t-lastframe>.065:
    f='frame_%05d.png'%len(r['frames']);assert S.capture_survival_viewport(p,str(out/f));r['frames'].append({'file':f,'t':t,'case':case['name']});lastframe=t
  if state=='settle' and t-stamp>1.2:
   case['remaining_projectiles']=len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile));assert not case['remaining_projectiles']
   del case['_target'];del case['_other'];del case['_seen'];case['result']='recorded';state='setup'
 except Exception:
  if case:
   for k in ['_target','_other','_seen']:case.pop(k,None)
  finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
