"""PIE smoke for real neutral/fire orbit, guard and focus. Never saves assets."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'NeutralFocus/PIE';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
u.load_asset('/Game/Skills/Greystone/FX/NS_BattleFocus_NeutralRing')
u.load_asset('/Game/Skills/Greystone/FX/NS_BattleFocus_NeutralStart')
state={'stage':'warm','cases':[]};started=time.monotonic();stamp=started
cases=[(5,False),(5,True)]
world=player=target=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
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
   L.set_skill_test_attribute(player,'HealthRegen',0);state['stage']='next'
  if state['stage']=='next':
   if not cases:finish();return
   slot,fire=cases.pop(0);assert L.configure_school_buff_test(player,slot,fire),'school fixture'
   d=player.player_state.initial_skill_slots[slot].definition
   state['case']={'slot':slot,'fire':fire,'base_armor':attr('Armor'),'base_crit':attr('CriticalChance'),'base_speed':attr('AttackSpeed')}
   state['cases'].append(state['case']);state['definition']=d.get_path_name()
   assert L.inject_skill_test_input(player,slot),'input rejected'
   stamp=u.GameplayStatics.get_time_seconds(world);state['stage']='run';return
  if state['stage']=='run':
   c=state['case'];slot=c['slot'];d=u.load_asset(state['definition']);age=u.GameplayStatics.get_time_seconds(world)-stamp
   if age>.1:L.inject_skill_test_input(player,slot,False)
   visuals=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual)
   if not c['fire'] and visuals:
    comps=visuals[0].get_components_by_class(u.NiagaraComponent)
    if not c.get('burst') and any(x.get_asset()==d.focus_neutral_start_niagara and x.is_active() for x in comps):
     c['burst']=True;c['burst_time']=age
     u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'neutral-start.png').as_posix()+'" -nosuffix')
   if not c['fire'] and c.get('burst'):
    for delay in [.12,.25,.4]:
     key='burst-shot-'+str(delay)
     if age-c['burst_time']>delay and not c.get(key):
      c[key]=True
      u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(key+'.png')).as_posix()+'" -nosuffix')
      break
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
    else:
     assert abs(attr('AttackSpeed')-c['base_speed']*1.10)<.01,'independent speed'
     assert abs(attr('CriticalChance')-min(1.,c['base_crit']+.10))<.01,'crit growth'
     visuals=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual);assert len(visuals)==1,'focus visual missing'
     components=visuals[0].get_components_by_class(u.NiagaraComponent)
     assert any(x.get_asset()==d.focus_neutral_loop_niagara and x.is_active() for x in components),'shared ring missing'
     assert any(x.get_asset()==(d.focus_loop_niagara if c['fire'] else d.focus_neutral_loop_niagara) and x.is_active() for x in components),'focus variant'
     if not c['fire']:assert not any(x.get_asset()==d.focus_loop_niagara or x.get_asset()==d.focus_trail_niagara for x in components),'neutral fire leak'
    c['checked']=True
    if not c['fire']:
     assert c.get('burst'),'neutral start missing'
     assert L.count_skill_test_sound(player,d.focus_loop_sound)==0,'fire audio leak'
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/f"slot{slot+1}_{'fire' if c['fire'] else 'neutral'}.png").as_posix()+'" -nosuffix')
   if not c['fire'] and age>3 and not c.get('refreshed'):
    player.set_actor_location(player.get_actor_location()+u.Vector(120,0,0),False,True)
    assert L.inject_skill_test_input(player,5),'refresh input'
    c['refreshed']=True
   if not c['fire'] and age>6 and not c.get('refresh_checked'):
    assert len(visuals)==1,'refresh duplicated or expired'
    assert abs(attr('AttackSpeed')-c['base_speed']*1.1)<.01,'refresh stacked stats'
    ring=next(x for x in visuals[0].get_components_by_class(u.NiagaraComponent) if x.get_asset()==d.focus_neutral_loop_niagara)
    assert (ring.get_world_location()-player.mesh.get_socket_location('pelvis')-d.focus_neutral_loop_offset).length()<2,'ring did not follow'
    c['refresh_checked']=True
   duration=11 if not c['fire'] else 8
   if age<duration:return
   if slot==3:assert attr('Shield')==0 and abs(attr('Armor')-c['base_armor'])<.01,'shield cleanup'
   if slot==5:assert abs(attr('AttackSpeed')-c['base_speed'])<.01 and not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual),'focus cleanup'
   if slot==1:assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'orbit cleanup'
   state['stage']='next'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
