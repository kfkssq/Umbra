"""Actual equipment school selection, cast snapshot, particles, audio gate and expiry."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitSchools';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','cases':[]};started=time.monotonic();stamp=started
cases=list(range(-1,6));names=['Neutral','Fire','Lightning','Cold','Radiant','Poison','Shadow'];enums=[u.UmbraWeaponDamageType.FIRE,u.UmbraWeaponDamageType.LIGHTNING,u.UmbraWeaponDamageType.COLD,u.UmbraWeaponDamageType.RADIANT,u.UmbraWeaponDamageType.POISON,u.UmbraWeaponDamageType.SHADOW]
world=player=None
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
  assert time.monotonic()-started<240,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
   state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   i=cases.pop(0);assert L.configure_element_school_test(player,1,i)
   state['case']={'element':i,'name':names[i+1]};state['cases'].append(state['case'])
   assert L.inject_skill_test_input(player,1);stamp=time.monotonic();state['stage']='run';return
  if state['stage']=='run':
   age=time.monotonic()-stamp;c=state['case'];i=c['element'];d=player.player_state.initial_skill_slots[1].definition
   if age>.1:L.inject_skill_test_input(player,1,False)
   if age<2:return
   if not c.get('checked'):
    actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword);assert len(actors)==1
    a=actors[0];fx=a.get_components_by_class(u.NiagaraComponent)
    if i<0:assert not any(x.is_active() for x in fx),'neutral has elemental effect'
    else:
     v=d.orbit_school_visuals[enums[i]] if i>0 else None
     trail=v.trail if v else d.orbit_trail_niagara;aura=v.aura if v else d.orbit_sword_niagara
     assert any(x.get_asset()==trail and x.is_active() for x in fx),'trail selection'
     assert any(x.get_asset()==aura and x.is_active() for x in fx),'aura selection'
     c['trail_particles']=L.count_orbit_niagara_particles(a,trail);c['aura_particles']=L.count_orbit_niagara_particles(a,aura)
     assert c['trail_particles']>0 and c['aura_particles']>0,'empty effect'
    assert bool(L.count_skill_test_sound(player,d.orbit_loop_sound))==(i==0),'fire audio gate'
    # Removing the equipment during this cast must not remove its captured cosmetics.
    assert L.configure_element_school_test(player,1,-1)
    c['checked']=True
    u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(c['name']+'.png')).as_posix()+'" -nosuffix')
   if age<3:return
   if not c.get('snapshot_checked'):
    a=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword)[0]
    if i>=0:assert sum(x.is_active() for x in a.get_components_by_class(u.NiagaraComponent))==2,'snapshot changed'
    c['snapshot_checked']=True
   if age<12:return
   assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'expiry cleanup'
   state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
