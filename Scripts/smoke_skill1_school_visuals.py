"""Rendered production skill-1 casts: school selection, flight frame, swap snapshot and cleanup.
Transient equipment fixtures use the existing school resolver; never save assets.
"""
import unreal as u, time, json, traceback, math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/globals().get('REVIEW_OUTPUT','Skill1Schools')
out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
visual_slow='-VisualSlowMo' in u.SystemLibrary.get_command_line()
schools=[u.UmbraWeaponDamageType.FIRE,u.UmbraWeaponDamageType.LIGHTNING,u.UmbraWeaponDamageType.COLD,u.UmbraWeaponDamageType.RADIANT,u.UmbraWeaponDamageType.POISON,u.UmbraWeaponDamageType.SHADOW]
cases=[dict(school=i,mode='hit',yaw=0) for i in range(-1,6)]
for i,s in enumerate(schools):
 if s in d.projectile_school_visuals:
  cases.extend([dict(school=i,mode='moving_expiry',yaw=90),dict(school=i,mode='expiry',yaw=180)])
if 'REVIEW_CASES' in globals():cases=globals()['REVIEW_CASES']
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camname=camera.get_name()
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[],cases=[]);began=time.monotonic();world=player=target=cam=None;stamp=0.;old_cd=0;slot=None;c=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,name):
 assert ok,name
 if name not in state['checks']:state['checks'].append(name)
def shot(name):
 if visual_slow:u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def dot(a,b):return a.x*b.x+a.y*b.y+a.z*b.z
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(old_cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 state['time_dilation']=.25 if visual_slow else 1.
 (out/('pie-visual.json' if visual_slow else 'pie.json')).write_text(json.dumps(state,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,cam,stamp,old_cd,slot,c
 try:
  assert time.monotonic()-began<240,state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   slot=next(i for i,s in enumerate(player.player_state.initial_skill_slots) if s.definition==d)
   state['slot']=slot;state['input']=player.player_state.initial_skill_slots[slot].input_tag.export_text()
   state['movement_fixture']='scripted world translation during windup and flight'
   # Keep the flight lane clear of prototype service NPCs/anvil near the default PlayerStart.
   state['start']=[player.get_actor_location().x-2200,player.get_actor_location().y-2200,player.get_actor_location().z]
   old_cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
   if visual_slow:u.GameplayStatics.set_global_time_dilation(world,.25)
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
   check(L.inject_skill_test_input(player,slot),'toggle actual slot')
   state['stage']='next';return
  now=u.GameplayStatics.get_time_seconds(world)
  if state['stage']=='next':
   if not cases:finish();return
   c=cases.pop(0);state['cases'].append(c);c['name']=str(c['school'])+'-'+c['mode'];c['samples']=[]
   player.set_actor_location(u.Vector(*state['start']),False,True)
   target=L.prepare_skill_test(world)
   check(L.configure_element_school_test(player,slot,c['school']),c['name']+' equip')
   direction=u.MathLibrary.get_forward_vector(u.Rotator(yaw=c['yaw']));c['direction']=[direction.x,direction.y,direction.z]
   target.set_actor_location(player.get_actor_location()+direction*1000,False,True)
   focus=player.get_actor_location()+direction*650;loc=focus+u.Vector(550,-650,900)
   cam.set_actor_location(loc,False,True);cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc,focus),False)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
   check(L.start_audio_test_attack(player,target),c['name']+' actual cast');stamp=now;state['stage']='run';return
  elapsed=now-stamp
  if c['mode']=='moving_expiry':
   step=dt*(.25 if visual_slow else 1.)
   player.set_actor_location(player.get_actor_location()+u.Vector(120*step,70*step,0),False,True)
  waves=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile)
  if waves:
   check(len(waves)==1,c['name']+' single projectile');p=waves[0]
   # OnRep_Impact hides the native Niagara component before the replicated actor grace period.
   if any(x.get_name()=='FlightNiagara' and not x.is_visible() for x in p.get_components_by_class(u.NiagaraComponent)):c['impact']=True
   style=d.projectile_school_visuals.get(schools[c['school']]) if c['school']>=0 else None
   cls=style.visual_class if style and style.visual_class else d.projectile_visual_class
   visuals=u.GameplayStatics.get_all_actors_of_class(world,cls)
   if visuals:
    check(len(visuals)==1,c['name']+' single visual')
    v=visuals[0]
    expected_fx=u.get_default_object(cls).get_editor_property('Projectile')
    if any(x.is_active() and x.get_asset()==expected_fx for x in v.get_components_by_class(u.NiagaraComponent)):c['niagara_active']=True
    check(all(not x.is_active() for x in v.get_components_by_class(u.ProjectileMovementComponent)),c['name']+' vendor movement disabled')
    width=style.reference_width if style else d.projectile_visual_reference_width
    scale=v.get_actor_scale3d()
    check(abs(scale.x*width-2*d.target_line_half_width)<.01 and abs(scale.x-scale.y)<.0001 and abs(scale.x-scale.z)<.0001,c['name']+' uniform authored width')
    check(v.get_attach_parent_actor()==p,c['name']+' attached to projectile')
    check((v.get_actor_location()-p.get_actor_location()).length()<.1,c['name']+' no origin offset')
    check(not any(x.is_active() for x in p.get_components_by_class(u.NiagaraComponent)),c['name']+' no old Niagara overlay')
    if style:check(not u.GameplayStatics.get_all_actors_of_class(world,d.projectile_visual_class),c['name']+' neutral visual replaced')
    if 'spawn' not in c:
     c['spawn']=elapsed;c['visual']=cls.get_path_name();c['origin']=[p.get_actor_location().x,p.get_actor_location().y,p.get_actor_location().z]
     forward=p.get_actor_forward_vector();c['direction']=[forward.x,forward.y,forward.z]
     check(L.configure_element_school_test(player,slot,-1),c['name']+' swap after launch')
     if c['mode']!='hit':target.set_actor_location(player.get_actor_location()+u.Vector(4000,4000,0),False,True)
    pos=p.get_actor_location();origin=u.Vector(*c['origin']);direction=u.Vector(*c['direction']);delta=pos-origin
    check((delta-direction*dot(delta,direction)).length()<1.,c['name']+' independent straight world trajectory')
    check(dot(p.get_actor_forward_vector(),direction)>.999,c['name']+' collision direction unchanged')
    c['samples'].append([elapsed,pos.x,pos.y,pos.z])
    for suffix,delay in [('early',.12),('late',.33)]:
     if elapsed-c['spawn']>=delay and not c.get(suffix):shot(c['name']+'-'+suffix);c[suffix]=True
  if elapsed<2.7:return
  check('spawn' in c and (not visual_slow or c.get('late')),c['name']+' visible through flight after swap')
  check(c.get('niagara_active'),c['name']+' saved Niagara actually active during flight')
  check(not waves,c['name']+' projectile cleaned')
  for cls in [d.projectile_visual_class]+[v.visual_class for v in d.projectile_school_visuals.values() if v.visual_class]:
   check(not u.GameplayStatics.get_all_actors_of_class(world,cls),c['name']+' visual cleaned')
  c['health']=L.read_test_attribute(target,'Health')
  check(bool(c.get('impact'))==(c['mode']=='hit'),c['name']+' authoritative impact or expiry outcome')
  c['result']='passed';shot(c['name']+'-clean');state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
