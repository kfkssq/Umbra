"""Controlled GAS speed fixtures; real movement input and final-pose foot trajectory sampling."""
import unreal as u,json,time,traceback
from pathlib import Path
baseline='-LocomotionBaseline' in u.SystemLibrary.get_command_line()
lowfps='-LocomotionLowFPS' in u.SystemLibrary.get_command_line()
out=Path(u.Paths.project_saved_dir())/'RogueLocomotion'/('Before' if baseline else 'After30' if lowfps else 'After')
out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'cases':[],'speed_fixtures_cm_s':[250,500,750],'assets_saved':False,'audio_audition':False}
state='start';began=stamp=time.monotonic();busy=False;index=0;case=None;recording=False

def vec(v):return [v.x,v.y,v.z]
def finish(error=''):
    global recording
    if recording:
        u.AudioMixerLibrary.stop_recording_output(world,u.AudioRecordingExportType.WAV_FILE,'rogue_footsteps',str(out.resolve()))
        recording=False
    report.update(result='failed' if error else 'recorded',error=error)
    (out/'samples.json').write_text(json.dumps(report),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()

def tick(dt):
    global state,stamp,busy,index,case,p,world,start_position,recording
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<160,'timeout'
        if state=='finish_audio':
            if time.monotonic()-stamp>1.:finish()
            return
        if state=='start':level.editor_request_begin_play();state='wait';stamp=time.monotonic();return
        if state=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
            assert isinstance(p.mesh.get_anim_instance(),u.UmbraBowAnimInstance)
            start_position=p.get_actor_location()
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            if lowfps:u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            if '-RecordFootsteps' in u.SystemLibrary.get_command_line():
                u.AudioMixerLibrary.start_recording_output(world,20.)
                recording=True
            report['audio']={k:str(p.get_component_by_class(u.UmbraAudioComponent).get_editor_property(k)) for k in ['foot_contact_steps','foot_contact_height','foot_lift_height']}
            state='next'
        if state=='next':
            if index>=3:
                if recording:
                    u.AudioMixerLibrary.stop_recording_output(world,u.AudioRecordingExportType.WAV_FILE,'rogue_footsteps',str(out.resolve()))
                    recording=False;state='finish_audio';stamp=time.monotonic();return
                finish();return
            speed=[250,500,750][index]
            p.set_actor_location(start_position,False,True)
            L.set_skill_test_attribute(p,'MoveSpeed',speed)
            case={'speed':speed,'samples':[]};report['cases'].append(case)
            stamp=u.GameplayStatics.get_time_seconds(world);state='move';u.log('ROGUE_FEET_CASE '+str(speed))
        t=u.GameplayStatics.get_time_seconds(world)-stamp
        if t<3:L.inject_movement_test_input(p,u.Vector2D(0,-1))
        ai=p.mesh.get_anim_instance();pos=p.get_actor_location();half=p.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height()
        row={'t':t,'position':vec(pos),'velocity':vec(p.get_velocity()),'rate':ai.run_play_rate,
             'foot_l':vec(p.mesh.get_socket_location('foot_l')),'foot_r':vec(p.mesh.get_socket_location('foot_r')),'floor_z':pos.z-half}
        for key in ['movement_blend_alpha']:
            try:row[key]=float(ai.get_editor_property(key))
            except Exception:pass
        case['samples'].append(row)
        if 1.4<t<1.65 and 'screenshot' not in case:
            case['screenshot']=True
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('speed_'+str(case['speed'])+'.png')).resolve().as_posix()+'" -nosuffix')
        if t>4.2:
            assert max(sum(x*x for x in r['velocity'][:2])**.5 for r in case['samples'])>case['speed']*.85,'fixture did not reach speed'
            index+=1;state='next'
    except Exception:finish(traceback.format_exc())
    finally:busy=False

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)

