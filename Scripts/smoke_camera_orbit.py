"""PIE exercises actual button/axis input, release/UI gates and navigation after orbit."""
import unreal as u,json,time,math,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CameraOrbit';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);L=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'checks':[]};state='warm';started=stamp=time.monotonic();busy=False;world=p=pc=arm=None;base=0;pose=None;distance=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def key(n):
    k=u.Key();k.set_editor_property('key_name',n);return k
def middle(held):L.inject_target_pointer(p,key('MiddleMouseButton'),held)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic()
def check(v,n):
    assert v,n
    r['checks'].append(n)
def yaw():return arm.get_world_rotation().yaw
def same(a,b):return abs((a-b+180)%360-180)<.1
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,world,p,pc,arm,base,pose,distance
    if busy:return
    busy=True
    try:
        assert time.monotonic()-started<180,'timeout'
        t=time.monotonic()-stamp
        if state=='warm':
            if t<10:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or t<15:return
            pc=p.get_controller();pc.remove_attribute_debug_panel();arm=p.get_component_by_class(u.SpringArmComponent)
            base=yaw();pose=p.get_actor_rotation().yaw;distance=arm.target_arm_length;r['initial_yaw']=base
            L.inject_camera_mouse_delta(p,100);check(same(yaw(),base),'Mouse delta without MMB does not orbit')
            middle(True);stage('held');return
        if t<.3:return
        if state=='held':
            L.inject_camera_mouse_delta(p,100);check(same(yaw(),base+30),'MMB + horizontal delta rotates 30 degrees')
            check(same(p.get_actor_rotation().yaw,pose),'Orbit does not rotate player')
            check(abs(arm.get_world_rotation().pitch+55)<.1 and arm.target_arm_length==distance,'Pitch and distance unchanged')
            L.inject_camera_mouse_delta(p,-700);check(same(yaw(),base-180),'Reverse drag rotates through 180 degrees')
            middle(False);stage('released');return
        if state=='released':
            L.inject_camera_mouse_delta(p,100);check(same(yaw(),base-180),'Release stops orbit')
            pc.toggle_character_menu();check(pc.is_character_menu_open(),'Character menu opened');middle(True);stage('menu');return
        if state=='menu':
            L.inject_camera_mouse_delta(p,100);check(same(yaw(),base-180),'Open menu blocks orbit')
            pc.toggle_character_menu();u.SystemLibrary.execute_console_command(world,'umbra.Camera.OrbitSensitivity 0');stage('disabled');return
        if state=='disabled':
            L.inject_camera_mouse_delta(p,100);check(same(yaw(),base-180),'Zero sensitivity disables rotation')
            u.SystemLibrary.execute_console_command(world,'umbra.Camera.OrbitSensitivity 0.3');middle(False)
            check(p.get_component_by_class(u.CameraComponent).get_forward_vector().x<-.5,'Camera faces toward linear map destination')
            check(bool(L.get_lab_navigation_path(p,u.Vector(800,0,0))),'Navigation path available after rotating')
            u.AIHelperLibrary.simple_move_to_location(pc,u.Vector(800,0,0));stage('walk');return
        if state=='walk':
            pos=p.get_actor_location()
            if math.hypot(pos.x-800,pos.y)>100:
                assert t<15,'Navigation stalled after orbit'
                return
            pc.stop_movement();check(True,'Character walks along route after orbit')
            u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(out/'forward_view.png').as_posix()+'"');stage('capture');return
        if state=='capture':
            if t<2:return
            check((out/'forward_view.png').exists(),'Captured rotated gameplay view');r['final_yaw']=yaw();finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
