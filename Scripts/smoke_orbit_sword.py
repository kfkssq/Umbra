"""Real Enhanced Input acceptance for toggled orbit sword, original locomotion and contact damage."""
import unreal as u,time,json,math
from pathlib import Path
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
out=Path(u.Paths.project_saved_dir()).resolve()/'SwordStorm';prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
oldcd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');started=time.monotonic()
pose=u.AnimPoseExtensions.get_reference_pose(u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone').get_editor_property('skeleton'))
axis=u.AnimPoseExtensions.get_bone_pose(pose,'sword_top',u.AnimPoseSpaces.WORLD).translation-u.AnimPoseExtensions.get_bone_pose(pose,'sword_bottom',u.AnimPoseSpaces.WORLD).translation
state={'stage':'start','cases':[]};cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death'];world=player=target=cur=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(oldcd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(prev[0],prev[1],bool(prev[2]))
 (out/'orbit-pie.json').write_text(json.dumps(state,indent=2),encoding='utf-8');u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,target,cur
 try:
  assert time.monotonic()-started<160,'Timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-started>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   state['camera_arm_length']=player.get_component_by_class(u.SpringArmComponent).get_editor_property('target_arm_length')
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1');state['stage']='next';return
  if state['stage']=='next':
   if not cases:finish();return
   mode=cases.pop(0);target=lib.prepare_skill_test(world);assert target
   lib.set_skill_test_attribute(player,'Health',100.);lib.set_skill_test_attribute(player,'Resource',0.)
   p=player.get_actor_location();cur=dict(mode=mode,start=u.GameplayStatics.get_time_seconds(world),origin=[p.x,p.y],samples=[]);state['cases'].append(cur);state['stage']='sample';return
  if state['stage']=='sample':
   t=u.GameplayStatics.get_time_seconds(world)-cur['start'];mode=cur['mode'];end=.22 if mode=='cancel_windup' else (11.5 if mode=='expiry' else 7.)
   lib.inject_skill_test_input(player,1,t<.08 or (mode!='expiry' and end<t<end+.08))
   if mode=='other_skill':lib.inject_skill_test_input(player,3,2.<t<2.08)
   if mode=='moving':lib.inject_movement_test_input(player,u.Vector2D(1 if t<4 else -1,0))
   p=player.get_actor_location();target.set_actor_location(p+u.Vector(0,1000 if mode=='empty' else 180,0),False,True)
   if mode=='death' and t>3 and not cur.get('killed'):lib.set_skill_test_attribute(player,'Health',0.);cur['killed']=True
   actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword)
   mesh=player.get_component_by_class(u.SkeletalMeshComponent);a=mesh.get_anim_instance()
   s=dict(t=t,count=len(actors),health=lib.read_test_attribute(target,'Health'),montage=a.is_any_montage_playing(),x=p.x,y=p.y,speed=player.get_velocity().length(),resource=lib.read_test_attribute(player,'Resource'))
   if actors:
    q=actors[0].get_actor_location();s.update(radius=math.hypot(q.x-p.x,q.y-p.y),angle=math.degrees(math.atan2(q.y-p.y,q.x-p.x)))
   if actors:
    direction=u.MathLibrary.quat_rotate_vector(u.MathLibrary.conv_rotator_to_quaternion(actors[0].get_actor_rotation()),axis)
    radial=q-p
    s['outward_dot']=(direction.x*radial.x+direction.y*radial.y+direction.z*radial.z)/(direction.length()*radial.length())
    face=u.MathLibrary.quat_rotate_vector(u.MathLibrary.conv_rotator_to_quaternion(actors[0].get_actor_rotation()),u.Vector(-0.8388454453,0.0360844267,0.5431723788))
    s['face_up_dot']=abs(face.z)/face.length()
    s['blade_visible']=actors[0].get_component_by_class(u.StaticMeshComponent).is_visible()
    definition=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
    s['trail_particles']=lib.count_orbit_niagara_particles(actors[0],definition.orbit_trail_niagara) if definition.orbit_trail_niagara else lib.count_storm_particles(actors[0],definition.orbit_trail)
   cur['samples'].append(s)
   if actors and not s.get('blade_visible',True) and s.get('trail_particles',0)>0 and not cur.get('fade_shot'):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('orbit-trail-fade-'+mode+'.png')).as_posix()+'" -nosuffix');cur['fade_shot']=True
   if mode in ['stationary','moving'] and 2.<t<2.2 and not cur.get('shot'):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('orbit-'+mode+'.png')).as_posix()+'" -nosuffix');cur['shot']=True
   if mode in ['stationary','moving'] and 5.<t<5.2 and not cur.get('late_shot'):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('orbit-visible-late-'+mode+'.png')).as_posix()+'" -nosuffix');cur['late_shot']=True
   if t>end+1:
    samples=cur['samples'];live=[s for s in samples if 1.5<s['t']<6.8]
    assert all(s['resource']==0 for s in samples),'Resource charged'
    assert s['count']==0,'Toggle or death left sword alive'
    if mode=='cancel_windup':assert not any(x['count'] for x in samples),'Cancelled windup spawned sword'
    elif mode!='death':
     assert live and all(x['count']==1 for x in live),'Release cancelled toggle or duplicate swords'
     assert all(x.get('trail_particles',0)>0 for x in live),'Trail stopped during orbit'
     assert any(not x.get('blade_visible',True) and x.get('trail_particles',0)>0 for x in samples),'Trail killed immediately with sword'
     tail=[x for x in samples if x['t']>end+.1]
     assert max(x['health'] for x in tail)==min(x['health'] for x in tail),'Damage continued during trail fade'
     if mode!='other_skill':assert all(not x['montage'] for x in live),'Character remains in skill animation'
     else:assert any(x['montage'] for x in live if 2.1<x['t']<3.),'Other skill did not play during orbit'
     if mode=='expiry':
      spawn=next(x['t'] for x in samples if x['count'])
      retired=next(x['t'] for x in samples if x.get('blade_visible')==False)
      assert abs(retired-spawn-10.)<.15,'Duration is not 10 seconds from spawn'
     assert all(abs(x['radius']-180)<15 for x in live),'Orbit not following player'
     assert all(x['outward_dot']>.999 for x in live),'Hilt does not point toward character'
     assert all(x['face_up_dot']>.999 for x in live),'Sword broad face is not horizontal'
     assert max(x['angle'] for x in live)-min(x['angle'] for x in live)>300,'Sword not orbiting'
     if mode=='empty':assert s['health']==10000,'Damage outside orbit'
     else:assert s['health']<9990,'Sword not dealing recurring contact damage'
    if mode=='moving':assert any(x['speed']>100 for x in live),'Movement blocked'
    cur['result']='passed';state['stage']='next'
 except Exception as e:u.log_error('ORBIT_TEST_FAILED '+repr(e));finish(repr(e))
cb=u.register_slate_post_tick_callback(tick)



