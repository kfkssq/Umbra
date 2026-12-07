"""Dedicated interactive PIE capture. This script sends NO gameplay input.
Stop by creating Saved/RogueMobile/<take>/stop.txt, or after 180 seconds.
"""
import unreal as u
import time,json,os,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueMobile'/os.environ.get('UMBRA_MOBILE_TAKE','SystemInput01');out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary;S=u.UmbraSurvivalTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'input':'OS keyboard/mouse via computer-use SendInput; no Enhanced Input injection','frames':[],'samples':[],'audio':False,'errors':[]}
state='boot';started=time.monotonic();stamp=0.;last=0.;p=None;busy=False
level.editor_request_begin_play()
def finish(error=''):
    global state,stamp
    if error:r['errors'].append(error)
    (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    level.editor_request_end_play();state='exit';stamp=time.monotonic()
def tick(dt):
    global state,stamp,last,p,busy
    if busy:return
    busy=True
    try:
        if state=='exit':
            if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
        if not level.is_in_play_in_editor():return
        w=ed.get_game_world();p=u.GameplayStatics.get_player_character(w,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(w)
        if state=='boot':
            if time.monotonic()-started<12:return
            pc=p.get_controller()
            if pc.is_character_menu_open():pc.toggle_character_menu()
            targets=list(u.GameplayStatics.get_all_actors_of_class(w,u.UmbraEnemyCharacter))
            for i,a in enumerate(targets):a.set_actor_location(p.get_actor_location()+u.Vector(0 if i==0 else 230 if i==1 else 4000+i*200,650 if i<2 else 0,0),False,True)
            r['targets']=[a.get_name() for a in targets[:2]]
            u.SystemLibrary.execute_console_command(w,'t.MaxFPS 30')
            L.set_lab_hardware_input_enabled(p,True)
            (out/'ready.txt').write_text('interactive PIE ready',encoding='utf8');state='record';stamp=time.monotonic()
        a=p.mesh.get_anim_instance();m=a.get_current_active_montage();v=p.get_velocity();pos=p.get_actor_location()
        r['samples'].append({'t':t,'wall':time.time(),'position':[pos.x,pos.y,pos.z],'velocity':[v.x,v.y,v.z],'montage':m.get_name() if m else '', 'weight':S.read_evade_montage_weight(p,m) if m else 0,'resource':L.read_test_attribute(p,'Resource')})
        if t-last>.1:
            f='frame_%05d.png'%len(r['frames']);r['frames'].append({'file':f,'t':t,'ok':bool(S.capture_survival_viewport(p,str(out/f)))});last=t
        if (out/'stop.txt').exists() or time.monotonic()-stamp>180:finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
