"""Rendered PIE spatial review: real navigation followed by transient camera views."""
import unreal as u
import json,time,traceback,math
from pathlib import Path
OUT=Path(u.Paths.project_saved_dir()).resolve()/'HallowedShowcase'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatShowcase')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
views=[('01_preparation',0,1600,0,-60),('02_basic',2600,1800,0,-60),('03_group',5400,2000,0,-60),('04_elite',8400,2000,0,-60),('05_antechamber',10600,1400,0,-60),('06_boss',12800,2300,0,-60),('07_side',5400,1100,90,-55),('08_reverse',5400,1100,180,-55),('09_other_side',5400,1100,270,-55),('00_overview',6500,17000,0,-90)]
r={'walk':[],'views':[],'cutaway':[]};state='warm';started=stamp=time.monotonic();index=0;busy=False;world=p=pc=arm=cam=None
structures=[]
route=list(range(0,14000,700))+[12800]
visual='-ShowcaseVisualOnly' in u.SystemLibrary.get_command_line()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic();(OUT/'live.json').write_text(json.dumps(dict(stage=s,index=index)))
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,elapsed=time.monotonic()-started)
    (OUT/('visual.json' if visual else 'preview.json')).write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,index,world,p,pc,arm,cam
    if busy:return
    busy=True
    try:
        assert time.monotonic()-started<420,'timeout'
        t=time.monotonic()-stamp
        if state=='warm':
            if t<10:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or t<18:return
            pc=p.get_controller();arm=p.get_component_by_class(u.SpringArmComponent);cam=p.get_component_by_class(u.CameraComponent)
            for a in u.GameplayStatics.get_all_actors_with_tag(world,'DungeonCutaway'):
                for c in a.get_components_by_class(u.PrimitiveComponent):structures.append((c,c.get_collision_enabled()))
            r['player']=p.get_class().get_path_name();stage('place' if visual else 'prepare');return
        if state=='prepare':
            path=u.UmbraSkillEditorLibrary.get_lab_navigation_path(p,u.Vector(route[index],0,0))
            r['walk'].append(dict(target=route[index],path_points=len(path)))
            assert path,'No navigation path at '+str(route[index])
            u.AIHelperLibrary.simple_move_to_location(pc,u.Vector(route[index],0,0));stage('walk');return
        if state=='walk':
            pos=p.get_actor_location();distance=math.hypot(pos.x-route[index],pos.y)
            if distance>90:
                assert t<18,'Stalled at '+str(pos)+' toward '+str(route[index]);return
            assert 30<pos.z<260,'Floor height '+str(pos)
            r['walk'][-1].update(seconds=t,remaining_cm=distance);index+=1
            if index<len(route):stage('prepare')
            else:index=0;pc.stop_movement();stage('place')
            return
        if state=='place':
            name,x,length,yaw,pitch=views[index]
            # Near-wall views deliberately put architecture between camera and pawn.
            py=-900 if name=='07_side' else (900 if name=='09_other_side' else 0)
            px=x+900 if name=='08_reverse' else x
            pc.stop_movement();p.set_actor_location(u.Vector(px,py,120),False,True)
            arm.target_arm_length=length;arm.set_world_rotation(u.Rotator(pitch=pitch,yaw=yaw),False,False)
            stage('settle');return
        if state=='settle':
            if t<3:return
            name=views[index][0]
            unchanged=all(c.get_collision_enabled()==collision for c,collision in structures)
            assert unchanged,'Cutaway changed physical collision'
            hidden=sum(bool(c.get_editor_property('hidden_in_game')) for c,_ in structures)
            r['cutaway'].append(dict(view=name,hidden_components=hidden,collision_unchanged=unchanged))
            u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(OUT/(name+'.png')).as_posix()+'"')
            stage('capture');return
        if state=='capture':
            if t<2:return
            name=views[index][0];assert (OUT/(name+'.png')).exists(),name
            r['views'].append(name);index+=1
            if index<len(views):stage('place')
            else:finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
