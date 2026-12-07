"""Rendered directional impulse/recovery regression in the saved test formations."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyKnockback';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
cam=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector(0,0,300));cam.set_actor_label('RecoilValidationCamera')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'cases':[]};began=time.monotonic();stamp=0;world=p=cam=e=cc=anim=None;cases=[];index=-1;row={};origin=None;fwd=right=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def stage(s):
 global stamp
 state['stage']=s;stamp=u.GameplayStatics.get_time_seconds(world)
def shot(name):check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/(name+'.png'))),'capture '+name)
def finish(err=''):
 global exit_started,exit_cb
 state.update(result='failed' if err else 'passed',error=err)
 (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if world:u.SystemLibrary.execute_console_command(world,'t.MaxFPS 0')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb)
 # EndPIE is queued: allow world teardown to finish before closing the editor process.
 exit_started=time.monotonic();exit_cb=u.register_slate_post_tick_callback(close_editor)
def close_editor(dt):
 if level.is_in_play_in_editor() or time.monotonic()-exit_started<2:return
 u.unregister_slate_post_tick_callback(exit_cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_case():
 global index,e,cc,anim,row,origin,fwd,right
 index+=1
 if index>=len(cases):stage('wallsetup');return
 e,key,side,fps=cases[index];cc=e.get_component_by_class(u.UmbraEnemyControlComponent);anim=e.mesh.get_anim_instance()
 L.set_skill_test_attribute(e,'Toughness',0.)
 e.set_actor_rotation(u.Rotator(pitch=0,yaw=37,roll=0),False)
 fwd=e.get_actor_forward_vector();right=e.get_actor_right_vector();origin=e.get_actor_location()
 cam.set_actor_location(origin+fwd*500-right*400+u.Vector(0,0,180),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin+u.Vector(0,0,15)),False)
 u.SystemLibrary.execute_console_command(world,'t.MaxFPS '+str(fps))
 row={'kind':key,'side':side,'fps':fps,'samples':[]};state['cases'].append(row);stage('idle')
def tick(dt):
 global world,p,cam,origin
 try:
  assert time.monotonic()-began<240,'timeout '+state['stage']
  s=state['stage']
  if s=='start':
   if time.monotonic()-began<4:return
   level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   group=[a for a in enemies if a.get_actor_label().startswith('Formation_')]
   check(len(group)==36 and all(not a.get_editor_property('ai_behavior_enabled') for a in group),'saved 36 formations remain passive')
   for a in enemies:a.set_editor_property('ai_behavior_enabled',False)
   for fps in [30,120]:
    for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']:
     a=next(a for a in group if a.get_actor_label()=='Formation_'+key+'_R3C2')
     check(abs(a.get_component_by_class(u.UmbraEnemyControlComponent).broken_poise_knockback_speed-200)<.1,key+' default ordinary impulse speed')
     for side in ['Front','Back','Left','Right']:cases.append((a,key,side,fps))
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='RecoilValidationCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.);next_case();return
  t=u.GameplayStatics.get_time_seconds(world)-stamp
  if s=='idle' and t>.3:
   row['head_idle']=e.mesh.get_socket_location('head').z-e.get_actor_location().z
   if row['side']=='Front' and row['fps']==30:shot(row['kind']+'-ready')
   velocity={'Front':fwd*(-1.),'Back':fwd*1.,'Left':right*1.,'Right':right*(-1.)}[row['side']]*200
   row['velocity']=str(velocity);row['forward']=str(fwd);row['profile']={n:str(e.definition.recovery.get_editor_property(n)) for n in ['knockback','knockback_from_back','knockback_from_left','knockback_from_right']}
   origin=e.get_actor_location();cc.knockback(velocity);check(cc.is_controlled(),str(index)+' control begins');stage('recoil');return
  if s=='recoil':
   clip=anim.get_editor_property('control_animation')
   if t>.05 and not row.get('clip'):
    row['clip']=clip.get_name() if clip else '';check(('Recoil'+row['side']) in row['clip'],str(index)+' correct directional sequence')
   row['samples'].append({'t':t,'distance':(e.get_actor_location()-origin).length(),'head':e.mesh.get_socket_location('head').z-e.get_actor_location().z,'yaw':e.get_actor_rotation().yaw,'controlled':cc.is_controlled()})
   if t>.25 and not row.get('peak'):
    row['peak']=True
    if row['side']=='Front' and row['fps']==30:shot(row['kind']+'-impact')
   if t>.6 and not row.get('settle'):
    row['settle']=True
    if row['side']=='Front' and row['fps']==30:shot(row['kind']+'-settle')
   if t>1.35:
    check(not cc.is_controlled(),str(index)+' complete recovery')
    check(abs((e.get_actor_location()-origin).length()-16)<1,str(index)+' 16cm displacement independent of frame rate')
    late=[x['distance'] for x in row['samples'] if x['t']>.2];check(max(late)-min(late)<.5,str(index)+' no translation during settling')
    check(all(abs(x['yaw']-37)<.1 for x in row['samples']),str(index)+' victim never rotates toward hit')
    check(min(x['head'] for x in row['samples'])>row['head_idle']-35,str(index)+' recoil never turns into partial collapse')
    check(abs(row['samples'][-1]['head']-row['head_idle'])<8,str(index)+' settles back to idle height')
    check(max(abs(b['head']-a['head']) for a,b in zip(row['samples'],row['samples'][1:]))<6,str(index)+' no abrupt stance jump during entry or exit')
    check(clip is not None and anim.get_editor_property('control_time')>.7,str(index)+' outgoing evaluator retains valid ending pose')
    next_case();return
  if s=='wallsetup':
   origin=e.get_actor_location();wall=L.spawn_skill_test_wall(p);check(wall is not None,'PIE collision fixture created')
   wall.set_actor_scale3d(u.Vector(.2,4,4));e.set_actor_rotation(u.Rotator(),False)
   wall.set_actor_location(origin+u.Vector(70,0,0),False,True);wall.set_actor_label('RecoilTestWall')
   cc.knockback(u.Vector(650,0,0));stage('wall');return
  if s=='wall' and t>1.4:
   check((e.get_actor_location()-origin).length()<35,'swept strong impulse stops at wall')
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor):
    if a.get_actor_label()=='RecoilTestWall':a.destroy_actor()
   cc.knockback(u.Vector(-200,0,0));stage('freeze_wait');return
  if s=='freeze_wait' and t>.04:
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))');u.AbilitySystemLibrary.add_loose_gameplay_tags(e,tags)
   state['freeze_pose']=anim.get_editor_property('control_time');origin=e.get_actor_location();stage('freeze');return
  if s=='freeze' and t>1.:
   check(cc.is_controlled() and (e.get_actor_location()-origin).length()<.1,'freeze pauses both recoil and displacement')
   check(abs(anim.get_editor_property('control_time')-state['freeze_pose'])<.05,'freeze preserves recoil animation time')
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))');u.AbilitySystemLibrary.remove_loose_gameplay_tags(e,tags);stage('thaw');return
  if s=='thaw' and t>1.4:
   check(not cc.is_controlled(),'thaw finishes recoil');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
