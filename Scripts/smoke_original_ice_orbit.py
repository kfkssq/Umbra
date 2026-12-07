"""Actual ice cast with untouched source prefab: component identity, motion, snapshots, cleanup and screenshots."""
import unreal as u,time,json,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitIceOriginal';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','cases':[]};started=time.monotonic();stamp=started
cases=['neutral','ice_stationary','ice_moving','ice_recall'];world=player=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,stamp
 try:
  assert time.monotonic()-started<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
   u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
   state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   name=cases.pop(0);assert L.configure_element_school_test(player,1,-1 if name=='neutral' else 2)
   state['case']={'name':name};state['cases'].append(state['case'])
   assert L.inject_skill_test_input(player,1);stamp=time.monotonic();state['stage']='run';return
  if state['stage']=='run':
   age=time.monotonic()-stamp;c=state['case'];d=player.player_state.initial_skill_slots[1].definition
   if age>.1:L.inject_skill_test_input(player,1,False)
   if age<2:return
   if c['name']=='ice_moving' and 2.5<age<5:
    player.set_actor_location(player.get_actor_location()+u.Vector(45*dt,0,0),False,True)
   prefabs=u.GameplayStatics.get_all_actors_of_class(world,d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].source_visual)
   if not c.get('checked'):
    orbit=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword);assert len(orbit)==1
    delta=orbit[0].get_actor_location()-player.get_actor_location()
    assert abs(math.hypot(delta.x,delta.y)-d.orbit_radius)<.2,'orbit radius changed'
    assert abs(delta.z-d.orbit_height)<.2,'orbit height changed'
    angle=math.degrees(math.atan2(delta.y,delta.x))
    old=d.orbit_sword_rotation;expected=u.Rotator(pitch=old.pitch,yaw=old.yaw+angle,roll=old.roll)
    assert (orbit[0].get_actor_forward_vector()-u.MathLibrary.get_forward_vector(expected)).length()<.002,'old orientation law changed'
    assert (orbit[0].get_actor_up_vector()-u.MathLibrary.get_up_vector(expected)).length()<.002,'old orbit plane changed'
    c['original_motion_frame']=True
    if c['name']=='neutral':
     assert not prefabs,'neutral ice leak'
     assert not any(x.is_active() for x in orbit[0].get_components_by_class(u.NiagaraComponent)),'neutral trail leak'
    else:
     assert len(prefabs)==1,'missing or duplicate source visual'
     assert not u.GameplayStatics.get_all_actors_of_class(world,d.orbit_fire_visual),'fire prefab leaked into ice'
     flame=next(x for x in orbit[0].get_components_by_class(u.AudioComponent) if x.get_name()=='FlameAudio')
     assert not flame.is_playing(),'ice borrowed fire loop audio'
     c['no_fire_visual_or_audio']=True
     a=prefabs[0];mesh=a.get_component_by_class(u.SkeletalMeshComponent);fx=a.get_component_by_class(u.NiagaraComponent)
     assert mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SK_Dual_Blade_Talon'
     assert mesh.get_material(0).get_path_name()=='/Game/Asset/SlashTrailElemental/Material/M_Weapon_Ice.M_Weapon_Ice'
     assert fx.get_asset().get_path_name()=='/Game/Asset/SlashTrailElemental/Niagara/Sword/NS_Sword_Ice.NS_Sword_Ice'
     c['particles']=L.count_orbit_niagara_particles(a,fx.get_asset());assert c['particles']>0
     active=[x for x in orbit[0].get_components_by_class(u.NiagaraComponent) if x.is_active()]
     assert len(active)==1 and active[0].get_asset()==d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].trail,'source trail missing or legacy effects active'
     c['trail_particles']=L.count_orbit_niagara_particles(orbit[0],d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].trail)
     assert c['trail_particles']>0,'no trail particles'
     positions=L.read_orbit_trail_positions(orbit[0],d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].trail)
     c['cpu_history_samples']=len(positions)
     c['player_location']=str(player.get_actor_location())
     c['trail_location']=str(active[0].get_world_location())
     c['position_samples']=[str(p) for p in positions[:6]]
     # Preserve source simulation settings; unavailable CPU Position readback needs screenshot verification.
     assert len(positions)>4 and max((p-positions[0]).length() for p in positions)>20,'no continuous ribbon history'
     assert L.configure_element_school_test(player,1,-1),'unequip'
    c['checked']=True
   if age>4 and not c.get('captured'):
    if c['name']!='neutral':assert len(prefabs)==1,'lost cast snapshot'
    u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(c['name']+'.png')).as_posix()+'" -nosuffix');c['captured']=True
   if c['name']=='ice_stationary' and age>6 and not c.get('zoom'):
    boom=player.get_component_by_class(u.SpringArmComponent);c['old_arm']=boom.target_arm_length;boom.set_editor_property('target_arm_length',550.);c['zoom']=True
   if c.get('zoom') and age>7 and not c.get('close'):
    u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/'ice_close.png').as_posix()+'" -nosuffix');c['close']=True
   if c.get('close') and age>9:player.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',c['old_arm'])
   if c['name']=='ice_recall' and age>5 and not c.get('recalled'):
    assert L.inject_skill_test_input(player,1),'recall input'
    c['recalled']=True
   if age<(10 if c['name']=='ice_recall' else 14):return
   assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'orbit expiry'
   assert not prefabs,'source prefab leaked'
   state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)

