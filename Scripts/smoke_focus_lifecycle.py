"""Real mixer + GAS focus refresh, snapshot, expiry and death cleanup; no asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'FocusOriginal';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
cases=[(0,False),(2,False),(4,False),(-1,False),(1,False),(3,False),(5,False),(4,True)]
state={'stage':'start','cases':[]};started=time.monotonic();world=player=None
sounds={n:u.load_asset('/Game/Skills/Greystone/Audio/'+n) for n in ['SW_OrbitSword_FireLoop','SW_Enchantment_ColdWind','SW_Enchantment_Sparkly','SW_Enchantment_Underwater','SW_Enchantment_Sizzle14','SW_Enchantment_Sizzle12']}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'lifecycle.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,player
    try:
        assert time.monotonic()-started<300,'timeout'
        if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
            target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
            L.set_skill_test_attribute(player,'HealthRegen',0);state['stage']='next'
        if state['stage']=='next':
            if not cases:finish();return
            school,death=cases.pop(0);assert L.configure_element_school_test(player,5,school)
            c={'school':school,'death':death,'accent_starts':[],'gaps':[]};state['case']=c;state['cases'].append(c)
            assert L.inject_skill_test_input(player,5);state['stamp']=u.GameplayStatics.get_time_seconds(world);state['stage']='run';return
        if state['stage']!='run':return
        c=state['case'];age=u.GameplayStatics.get_time_seconds(world)-state['stamp'];d=player.player_state.initial_skill_slots[5].definition
        if age>.1:L.inject_skill_test_input(player,5,False)
        actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual)
        counts={n:L.count_skill_test_sound(player,s) for n,s in sounds.items()}
        if 1.5<age<2.8 or 4.5<age<5.5:
            assert len(actors)==1,'focus refresh stacked or missing'
            for i,n in enumerate(list(sounds)[:4]):
                expected=int((c['school']==0 and i==0) or (c['school']==2 and i in [1,2]) or (c['school']==4 and i==3))
                assert counts[n]==expected,(n,counts)
            for school,style in d.focus_school_visuals.items():
                assert len(u.GameplayStatics.get_all_actors_of_class(world,style.source_visual))==int(int(school.value)==c['school']+3),'source count mismatch'
            c['checks']=c.get('checks',0)+1
            if not c.get('snapshot'):assert L.configure_element_school_test(player,5,-1);c['snapshot']=True
        active=counts['SW_Enchantment_Sizzle14']+counts['SW_Enchantment_Sizzle12'];assert active<=1,'accent overlap'
        if active and not c.get('accent_active'):
            c['accent_starts'].append(age)
            if 'accent_end' in c:c['gaps'].append(age-c['accent_end'])
        if not active and c.get('accent_active'):c['accent_end']=age
        c['accent_active']=bool(active)
        if age>3 and not c.get('refresh'):
            assert L.configure_element_school_test(player,5,c['school']);assert L.inject_skill_test_input(player,5);c['refresh']=True
        if c['death'] and age>6 and not c.get('killed'):
            assert len(actors)==1;L.set_skill_test_attribute(player,'Health',0);c['killed']=True
        if age>max(14,d.focus_duration+7):
            assert not actors and not any(counts.values()),'effects/audio survive lifecycle end'
            for style in d.focus_school_visuals.values():assert not u.GameplayStatics.get_all_actors_of_class(world,style.source_visual),'source survived'
            assert c.get('checks',0)>2
            if c['school']==4:assert c['accent_starts']
            c['cleanup']=True;state['stage']='next'
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
