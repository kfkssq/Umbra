"""Rendered PIE; direct targeting handlers, NOT physical keyboard/mouse acceptance.
No cooldown/invulnerability overrides. PrepareSkillTest freezes enemy AI/movement,
sets target health to 10000, resource to 100, regen/crit to zero; all are PIE-only.
"""
import unreal as u
import json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneCadence'/'PIE';out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;S=u.UmbraSurvivalTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
cases=[('normal',1),('double',2),('high',10),('snapshot',1),('cancel_before',1),('cancel_after',1),('repeat',2),('lowfps',10),('next_cast',2)]
r={'input':'direct RogueCoreTestInput targeting handlers; no OS input','audio':False,'fixture':'PrepareSkillTest freezes enemy AI/movement; target health 10000, resource 100, resource regen and crit zero; AttackSpeed 1/2/10; hardware input isolated','cases':[],'frames':[],'errors':[]}
state='boot';started=time.monotonic();stamp=0.;last_frame=0.;p=None;busy=False;case=None;seen=set();target=None
level.editor_request_begin_play()
def finish(error=''):
    global state,stamp
    if error:r['errors'].append(error)
    if p:L.set_skill_test_attribute(p,'AttackSpeed',r.get('original_speed',1));L.set_lab_hardware_input_enabled(p,True)
    (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    level.editor_request_end_play();state='exit';stamp=time.monotonic()
def tick(dt):
    global state,stamp,last_frame,p,busy,case,seen,target
    if busy:return
    busy=True
    try:
        if state=='exit':
            if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
        assert time.monotonic()-started<210,'timeout '+state
        if not level.is_in_play_in_editor():return
        w=ed.get_game_world();p=u.GameplayStatics.get_player_character(w,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(w)
        if state=='boot':
            if time.monotonic()-started<14:return
            r['original_speed']=L.read_test_attribute(p,'AttackSpeed');r['cooldown_override']=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            pc=p.get_controller()
            if pc.is_character_menu_open():pc.toggle_character_menu()
            L.set_lab_hardware_input_enabled(p,False);state='setup'
        if state=='setup':
            if not cases:finish();return
            name,speed=cases.pop(0)
            target=L.prepare_skill_test(w);target.set_actor_location(p.get_actor_location()+u.Vector(0,650,0),False,True)
            L.rogue_core_test_input(p,-1);assert L.rogue_core_test_input(p,0)
            assert L.set_skill_test_attribute(p,'AttackSpeed',speed)
            u.SystemLibrary.execute_console_command(w,'t.MaxFPS '+('10' if name=='lowfps' else '60'))
            phase=d.get_cast_phase_durations(speed)
            case={'name':name,'speed':speed,'release_expected':phase.x+phase.y,'total_expected':phase.x+phase.y+phase.z,'samples':[],'spawns':[],'resource_before':L.read_test_attribute(p,'Resource')};r['cases'].append(case)
            assert L.rogue_core_test_input(p,2,target),'activate'
            stamp=t;seen=set();state='cast'
        if state=='cast':
            elapsed=t-stamp;a=p.mesh.get_anim_instance();active=a.montage_is_active(d.montage)
            actors=u.GameplayStatics.get_all_actors_of_class(w,u.UmbraSkillProjectile)
            for actor in actors:
                if actor.get_name() not in seen:
                    seen.add(actor.get_name());case['spawns'].append({'t':elapsed,'position':a.montage_get_position(d.montage)})
            case['samples'].append({'t':elapsed,'position':a.montage_get_position(d.montage),'active':active,'weight':S.read_evade_montage_weight(p,d.montage)})
            name=case['name']
            if name=='snapshot' and elapsed>.1 and not case.get('changed'):
                L.set_skill_test_attribute(p,'AttackSpeed',10);case['changed']=True
            if name=='repeat' and .05<elapsed<.2:L.rogue_core_test_input(p,2,target)
            if name.startswith('cancel') and elapsed>(.1 if name=='cancel_before' else case['release_expected']+.08) and not case.get('cancelled'):
                L.interrupt_skill_test(p,False);case['cancelled']=True
            if elapsed>0 and not active and 'animation_end' not in case:case['animation_end']=elapsed
            if t-last_frame>=.08:
                f='frame_%05d.png'%len(r['frames']);assert S.capture_survival_viewport(p,str(out/f));r['frames'].append({'file':f,'t':t,'case':name});last_frame=t
            # Wait normal cooldown too: this script does not bypass the project's cooldown policy.
            if elapsed>max(4.5,case['total_expected']+1):
                assert len(case['spawns'])==(0 if name=='cancel_before' else 1),'wrong projectile count'
                if case['spawns']:
                    first=case['spawns'][0];tol=.25 if name=='lowfps' else .10
                    assert case['release_expected']-.025<=first['t']<=case['release_expected']+tol,'release timing'
                    assert abs(first['position']-d.strike_time)<(.2 if name=='lowfps' else .12),'release pose'
                assert not actors,'projectile lifetime leak'
                assert not active,'montage still active'
                assert abs(L.read_test_attribute(p,'Resource')-case['resource_before'])<.01,'resource changed'
                case['result']='passed';state='setup'
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
