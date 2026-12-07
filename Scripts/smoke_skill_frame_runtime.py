"""Real Greystone input and HUD state smoke test. No asset saves; leaves editor open."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SkillFrameRuntime';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
previous_cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
state={'stage':'start','checks':[],'samples':[]};started=time.monotonic();stamp=started
world=player=None;slots={};seen=set()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def check(ok,label):
    assert ok,label
    state['checks'].append(label)
def cmd(s):u.SystemLibrary.execute_console_command(world,s)
def shot(name):cmd('Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def view(i):return slots[i].read_view_state()
def press(i):assert lib.inject_skill_test_input(player,i)
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if world:cmd('umbra.Skills.IgnoreCooldowns '+str(previous_cd))
    if level.is_in_play_in_editor():level.editor_request_end_play()
    stage('cleanup')
def tick(dt):
    global world,player,slots
    try:
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='cleanup':
            if level.is_in_play_in_editor():return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
            u.unregister_slate_post_tick_callback(callback)
            return
        assert time.monotonic()-started<180,'timeout '+s
        if s=='start':level.editor_request_begin_play();stage('wait');return
        if s=='wait':
            if not level.is_in_play_in_editor() or elapsed<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            assert player;lib.prepare_skill_test(world)
            slots={w.slot_index:w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.is_in_viewport() or w.get_parent()}
            check(all(view(i).refined_frame for i in range(6)),'Greystone six slots opted in')
            check(view(6).refined_frame and view(7).refined_frame,'Utility slots share refined presentation')
            check(all(not view(i).refined_frame for i in slots if i>=8),'Empty slots have no state overlay')
            cmd('umbra.Skills.IgnoreCooldowns 0');press(0);stage('toggle');return
        if s=='toggle' and elapsed>.8:
            lib.inject_skill_test_input(player,0,False)
            check(view(0).effect_toggle,'Wave mode is a persistent toggle, not cast activity')
            shot('toggle');press(1);stage('orbit');return
        if s=='orbit' and elapsed>3:
            lib.inject_skill_test_input(player,1,False)
            check(view(1).effect_remaining>0 and not view(1).effect_toggle,'Orbit actor exposes finite cast-time lifetime')
            shot('toggles');stage('orbit-release');return
        if s=='orbit-release' and elapsed>.3:
            press(1);stage('orbit-off');return
        if s=='orbit-off' and elapsed>1:
            lib.inject_skill_test_input(player,1,False)
            check(view(1).effect_remaining==0,'Orbit manual off while actor exists removes ring')
            press(3);stage('guard');return
        if s=='guard':
            lib.inject_skill_test_input(player,3,False)
            v=view(3)
            if v.effect_remaining>0 and 'guard' not in seen:
                check(v.effect_duration>0,'Guard reads authoritative timer')
                check(v.cooldown_remaining>0,'Guard CD is separate from shield lifetime')
                check(lib.find_presentation_widget(slots[3],'Pb_Cooldown').get_visibility()==u.SlateVisibility.HIDDEN,'Old cooldown bar hidden')
                seen.add('guard');shot('guard-active')
            if elapsed>2 and 'guard-half' not in seen:
                seen.add('guard-half');shot('guard-half')
            if elapsed>8:
                check('guard' in seen and v.effect_remaining==0,'Expired shield removes ring')
                press(5);stage('focus')
            return
        if s=='focus':
            lib.inject_skill_test_input(player,5,False)
            v=view(5)
            if len(state['samples'])<180:state['samples'].append(dict(t=elapsed,effect=v.effect_remaining,duration=v.effect_duration,cd=v.cooldown_remaining,casting=v.active))
            if v.effect_remaining>0 and 'focus' not in seen:
                seen.add('focus');check(v.cooldown_remaining>0,'Focus GE and cooldown both observed');shot('focus-active')
            if v.effect_remaining>0 and not v.active and 'outlives' not in seen:
                seen.add('outlives');check(True,'Focus ring outlives cast montage');shot('focus-after-cast')
            if elapsed>9:
                check('focus' in seen and 'outlives' in seen and v.effect_remaining==0,'Focus ring ends with GE')
                state['before_off']=[view(0).effect_toggle,view(1).effect_remaining]
                press(0);stage('off-wave')
            return
        if s=='off-wave' and elapsed>1:
            lib.inject_skill_test_input(player,0,False)
            check(not view(0).effect_toggle,'Wave toggle off removes ring')
            stage('off');return
        if s=='off' and elapsed>1:
            lib.inject_skill_test_input(player,1,False)
            state['after_off']=[view(0).effect_toggle,view(1).effect_remaining]
            check(not view(0).effect_toggle and view(1).effect_remaining==0,'Wave and orbit inactive at end')
            shot('ready');finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
