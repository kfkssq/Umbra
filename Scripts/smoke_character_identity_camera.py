"""Actual orbit input, roster switching and rendered character-page identity. PIE only."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterIdentityCamera'
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'rotations':[]};stage='start';began=stamp=time.monotonic();cycle=0
def check(ok,label):
    assert ok,label
    report['checks'].append(label)
def near(a,b):return abs((a-b+180)%360-180)<.1
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def player():return u.GameplayStatics.get_player_character(world,0)
def boom():return player().get_component_by_class(u.SpringArmComponent)
def verify_name():
    roots=list(u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True))
    for widget in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraHeroInfo,False):
        owner=widget.get_outer()
        while owner and owner not in roots:owner=owner.get_outer()
        if not owner:continue
        text=L.find_presentation_widget(widget,'CharacterNameText')
        check(str(text.get_text())=='Greystone','Visible character-page name is Greystone')
        check(str(L.find_presentation_widget(widget,'CharacterClassText').get_text())=='战士','Class label stays warrior')
        report['session_player_name']=pc.player_state.get_player_name()
        return
    raise AssertionError('No attached HeroInfo')
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,stamp,world,pc,cycle,expected,pitch
    try:
        assert time.monotonic()-began<130,stage
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-began<14:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            pc.remove_attribute_debug_panel()
            L.prepare_skill_test(world)
            u.SystemLibrary.execute_console_command(world,'umbra.Camera.OrbitSensitivity 0.3')
            pc.toggle_character_menu();stage='name';stamp=time.monotonic();return
        if time.monotonic()-stamp<.8:return
        if stage=='name':
            verify_name();shot('greystone-name');pc.toggle_character_menu();stage='orbit';stamp=time.monotonic();return
        if stage=='orbit':
            key=u.Key();key.set_editor_property('key_name','MiddleMouseButton')
            L.inject_target_pointer(player(),key,True)
            stage='drag';stamp=time.monotonic();return
        if stage=='drag':
            b=boom();before=b.get_world_rotation();key=u.Key();key.set_editor_property('key_name','MiddleMouseButton')
            delta=[300,-500,1000,-700][cycle]
            L.inject_camera_mouse_delta(player(),delta);L.inject_target_pointer(player(),key,False)
            expected=b.get_world_rotation().yaw;pitch=b.get_world_rotation().pitch
            check(near(expected,before.yaw+delta*.3),'Real MMB orbit input '+str(cycle))
            old=player();check(pc.switch_to_next_character(),'Switch '+str(cycle));check(player()!=old,'Pawn replaced')
            check(near(boom().get_world_rotation().yaw,expected),'Yaw copied before first frame')
            stage='verify';stamp=time.monotonic();return
        if stage=='verify':
            rotation=boom().get_world_rotation();camera=player().get_component_by_class(u.CameraComponent).get_world_rotation()
            check(near(rotation.yaw,expected) and near(rotation.pitch,pitch),'Spring arm orientation persists '+str(cycle))
            check(near(camera.yaw,expected),'Rendered camera follows inherited yaw '+str(cycle))
            view=pc.player_camera_manager.get_camera_rotation()
            check(near(view.yaw,expected),'Player camera manager matches view '+str(cycle))
            report['rotations'].append({'cycle':cycle,'expected':expected,'boom_yaw':rotation.yaw,'camera_yaw':camera.yaw,'view_yaw':view.yaw})
            cycle+=1
            if cycle<4:stage='orbit';stamp=time.monotonic();return
            check(not pc.switch_to_character(-1),'Invalid switch rejected')
            check(near(boom().get_world_rotation().yaw,expected),'Rejected switch preserves view')
            pc.toggle_character_menu();stage='final-name';stamp=time.monotonic();return
        if stage=='final-name':verify_name();shot('greystone-returned');stage='done';stamp=time.monotonic();return
        if stage=='done':finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
