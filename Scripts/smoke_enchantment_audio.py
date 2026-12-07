"""PIE real-input audio lifecycle smoke; no asset saves, audible mixer enabled."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'EnchantmentAudio'
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','cases':[]};started=time.monotonic();world=player=None
cases=[(1,2),(1,4),(5,2),(5,4),(1,-1),(1,0)]
sounds={n:u.load_asset('/Game/Skills/Greystone/Audio/SW_Enchantment_'+n) for n in ['ColdWind','Sparkly','Underwater','Sizzle14','Sizzle12']}
for name,sound in sounds.items():
    assert sound and sound.get_editor_property('looping')==(name in ['ColdWind','Sparkly','Underwater'])
for path in ['/Game/Skills/Greystone/DA_SwordStorm','/Game/Skills/Greystone/DA_BattleFocus']:
    row=u.load_asset(path).enchantment_audio[u.UmbraWeaponDamageType.POISON]
    assert list(row.accents)==[sounds['Sizzle14'],sounds['Sizzle12']]
    assert abs(row.interval_min-.15)<.001 and abs(row.interval_max-.5)<.001
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'PIE.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def counts():return {n:L.count_skill_test_sound(player,s) for n,s in sounds.items()}
def tick(dt):
    global world,player
    try:
        assert time.monotonic()-started<240,'timeout'
        if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<14:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
            target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
            state['stage']='next'
        if state['stage']=='next':
            if not cases:finish();return
            slot,school=cases.pop(0);assert L.configure_element_school_test(player,slot,school)
            d=player.player_state.initial_skill_slots[slot].definition
            c={'slot':slot,'school':school,'starts':[],'gaps':[]};state['cases'].append(c);state['case']=c
            state['stamp']=u.GameplayStatics.get_time_seconds(world)
            assert L.inject_skill_test_input(player,slot);state['stage']='run';return
        if state['stage']=='run':
            c=state['case'];slot=c['slot'];school=c['school'];age=u.GameplayStatics.get_time_seconds(world)-state['stamp']
            if age>.1:L.inject_skill_test_input(player,slot,False)
            d=player.player_state.initial_skill_slots[slot].definition
            current=counts()
            if 2<age<3:
                expected=['ColdWind','Sparkly'] if school==2 else ['Underwater'] if school==4 else []
                for n in ['ColdWind','Sparkly','Underwater']:assert current[n]==int(n in expected),(n,current)
                assert L.count_skill_test_sound(player,d.orbit_loop_sound)==int(school==0) if slot==1 else True
                c['loops_checked']=True
                if not c.get('snapshot'):
                    assert L.configure_element_school_test(player,slot,-1);c['snapshot']=True
            active=current['Sizzle14']+current['Sizzle12']
            assert active<=1,'overlapping accents'
            if active and not c.get('accent_active',False):
                c['starts'].append(age)
                if 'accent_end' in c:
                    gap=age-c['accent_end'];c['gaps'].append(gap)
                    assert 0.0<=gap<=.8,'random gap outside bounds with frame tolerance: '+str(gap)
            if not active and c.get('accent_active',False):c['accent_end']=age
            c['accent_active']=bool(active)
            if age>3 and school==2 and slot==1 and not c.get('recalled'):
                assert L.inject_skill_test_input(player,slot);c['recalled']=True
            if age>3 and slot==5 and not c.get('refreshed'):
                assert L.configure_element_school_test(player,slot,school)
                assert L.inject_skill_test_input(player,slot);c['refreshed']=True
            if age>5 and slot==5 and age<6:
                expected=['ColdWind','Sparkly'] if school==2 else ['Underwater'] if school==4 else []
                for n in ['ColdWind','Sparkly','Underwater']:assert current[n]==int(n in expected),'refresh loop count: '+str(current)
                c['refresh_checked']=True
            limit=max(15.,d.focus_duration+6) if slot==5 else 14.
            if age<limit:return
            assert c.get('loops_checked')
            if school==4:
                assert c['starts'],'poison accents never played'
                if slot==1:assert c['gaps'],'second random accent never played'
            assert not any(current.values()),'audio survives expiry/recall'
            c['cleanup']=True;state['stage']='next'
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
