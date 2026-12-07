"""PIE smoke for real neutral/fire orbit, guard and focus. Never saves assets."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GuardFANPIE';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
cam=actors.spawn_actor_from_class(u.CameraActor,u.Vector());cam.set_editor_property('tags',['GuardLayerPreview'])
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'warm','cases':[]};started=time.monotonic();stamp=started
cases=[(3,i) for i in range(-1,6)]
world=player=target=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 actors.destroy_actor(cam)
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def attr(n):return L.read_test_attribute(player,n)
def tick(dt):
 global world,player,target,stamp
 try:
  assert time.monotonic()-started<180,'timeout'
  if state['stage']=='warm':
   if time.monotonic()-started<35:return
   level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<48:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
   target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
   L.set_skill_test_attribute(player,'HealthRegen',0)
   camera=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.actor_has_tag('GuardLayerPreview'))
   pos=player.get_actor_location();loc=pos+u.Vector(650,650,350)
   camera.set_actor_location_and_rotation(loc,u.MathLibrary.find_look_at_rotation(loc,pos),False,False)
   camera.camera_component.set_editor_property('field_of_view',45.)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(camera,0)
   state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   slot,fire=cases.pop(0);assert L.configure_element_school_test(player,slot,fire),'school fixture'
   d=player.player_state.initial_skill_slots[slot].definition
   state['case']={'slot':slot,'fire':fire>=0,'school':fire,'base_armor':attr('Armor'),'base_crit':attr('CriticalChance'),'base_speed':attr('AttackSpeed')}
   state['cases'].append(state['case']);state['definition']=d.get_path_name()
   assert L.inject_skill_test_input(player,slot),'input rejected'
   stamp=time.monotonic();state['stage']='run';return
  if state['stage']=='run':
   c=state['case'];slot=c['slot'];d=u.load_asset(state['definition']);age=time.monotonic()-stamp
   if age>.1:L.inject_skill_test_input(player,slot,False)
   if age<2:return
   if not c.get('checked'):
    if slot==1:
     actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword);assert actors,'orbit not spawned'
     flames=sum(1 for a in actors for fx in a.get_components_by_class(u.NiagaraComponent) if fx.get_asset()==d.orbit_sword_niagara and fx.is_active())
     assert bool(flames)==c['fire'],'orbit flame gate'
     count=L.count_skill_test_sound(player,d.orbit_loop_sound);assert bool(count)==c['fire'],'orbit flame audio gate'
    elif slot==3:
     assert attr('Shield')>0,'missing shield';assert attr('Armor')>c['base_armor'],'missing armor'
     c['shield']=attr('Shield');c['armor']=attr('Armor')
     effects=player.get_components_by_class(u.NiagaraComponent)
     orbit=[fx for fx in effects if fx.get_asset()==d.guard_orbit_niagara and fx.is_active()]
     shell=[fx for fx in player.get_components_by_class(u.ParticleSystemComponent) if fx.template in list(d.guard_school_effects.values()) and fx.is_active()]
     assert len(orbit)==1,'orbit must exist for both variants'
     assert len(shell)==int(c['fire']),'school shell gate'
     assert abs(d.guard_orbit_scale.x-.8)<.001,'orbit size regression'
     assert not d.guard_shell_niagara,'old Niagara shell must be disabled'
     assert str(d.guard_shell_color_parameter)=='None','school recoloring must be disabled'
     c['orbit_scale']=d.guard_orbit_scale.x
     if c['fire']:
      school=[u.UmbraWeaponDamageType.FIRE,u.UmbraWeaponDamageType.LIGHTNING,u.UmbraWeaponDamageType.COLD,u.UmbraWeaponDamageType.RADIANT,u.UmbraWeaponDamageType.POISON,u.UmbraWeaponDamageType.SHADOW][c['school']]
      assert shell[0].template==d.guard_school_effects[school],'wrong school selection'
      c['shell_asset']=shell[0].template.get_path_name()
      assert c['shell_asset'].startswith('/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/'),'must use original FAN asset'
      expected_name=f"P_Shield_01_{[1,5,2,3,4,5][c['school']]:02}"
      assert shell[0].template.get_name()==expected_name,'wrong authored color variant'
      assert L.configure_element_school_test(player,slot,-1),'clear school mid-cast'
     c['orbit_count']=len(orbit);c['shell_count']=len(shell)
    else:
     assert abs(attr('AttackSpeed')-c['base_speed']*1.10)<.01,'independent speed'
     assert abs(attr('CriticalChance')-min(1.,c['base_crit']+.10))<.01,'crit growth'
     visuals=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual);assert bool(visuals)==c['fire'],'focus fire visual gate'
    c['checked']=True
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/f"slot4_school{c['school']}.png").as_posix()+'" -nosuffix')
   if slot==3 and age>3 and not c.get('moved'):
    player.set_actor_location(player.get_actor_location()+u.Vector(80,0,0),False,True);c['moved']=True
   if slot==3 and 4<age<5 and not c.get('late_checked'):
    assert L.count_orbit_niagara_particles(player,d.guard_orbit_niagara)>0,'orbit ended before shield'
    if c['fire']:
     shell=[fx for fx in player.get_components_by_class(u.ParticleSystemComponent) if fx.template and fx.template.get_path_name()==c['shell_asset']]
     assert len(shell)==1 and shell[0].is_active(),'shell snapshot or lifetime changed'
     assert shell[0].get_num_active_particles()>0,'shell particles ended early'
     expected=player.get_actor_location()+d.guard_shell_offset
     assert (shell[0].get_world_location()-expected).length()<1.,'shell did not follow movement'
    c['late_checked']=True
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/f"late_school{c['school']}.png").as_posix()+'" -nosuffix')
   duration=12 if slot==1 else 8
   if age<duration:return
   if slot==3:
    assert attr('Shield')==0 and abs(attr('Armor')-c['base_armor'])<.01,'shield cleanup'
    assert not [fx for fx in player.get_components_by_class(u.NiagaraComponent) if fx.get_asset() in [d.guard_orbit_niagara,d.guard_shell_niagara]],'visual cleanup'
    assert not [fx for fx in player.get_components_by_class(u.ParticleSystemComponent) if fx.template in list(d.guard_school_effects.values())],'Cascade shell cleanup'
    if c.get('moved'):player.set_actor_location(player.get_actor_location()-u.Vector(80,0,0),False,True)
   if slot==5:assert abs(attr('AttackSpeed')-c['base_speed'])<.01 and not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual),'focus cleanup'
   if slot==1:assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'orbit cleanup'
   state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
