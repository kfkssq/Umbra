"""Walk the complete authored route without teleporting; inspect real gameplay frames."""
import unreal as u,json,time,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);L=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
visual='-LinearVisualOnly' in u.SystemLibrary.get_command_line()
route=[(500,0),(-1900,0),(-4800,0)] if visual else [(1200,0),(500,0),(-100,0),(-700,0),(-1400,0),(-2300,0),(-2900,0),(-3400,0),(-3900,0),(-4600,0),(-5300,0),(-5500,600),(-4300,600),(-4300,-600),(-5500,-600),(-5600,0)]
r={'walk':[],'camera':[],'visual_only_teleports':visual};state='warm';started=stamp=time.monotonic();index=0;busy=False;world=p=pc=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic();(out/'live.json').write_text(json.dumps(dict(stage=s,index=index)),encoding='utf8')
def shot(n):u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(out/(n+'.png')).as_posix()+'"')
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,elapsed=time.monotonic()-started)
    (out/('visual.json' if visual else 'preview.json')).write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,index,world,p,pc
    if busy:return
    busy=True
    try:
        assert time.monotonic()-started<400,'timeout'
        t=time.monotonic()-stamp
        if state=='warm':
            if t<10:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or t<18:return
            pc=p.get_controller();r['player']=p.get_class().get_path_name();shot('00_entrance');stage('prepare');return
        if state=='prepare':
            if t<1:return
            if visual:
                p.set_actor_location(u.Vector(*route[index],110),False,True);stage('capture');return
            dest=u.Vector(*route[index],0);path=L.get_lab_navigation_path(p,dest)
            r['walk'].append(dict(target=route[index],path_points=len(path)))
            assert path,'no path '+str(index)
            u.AIHelperLibrary.simple_move_to_location(pc,dest);stage('walk');return
        if state=='walk':
            pos=p.get_actor_location();d=math.hypot(pos.x-route[index][0],pos.y-route[index][1])
            assert 30<pos.z<260,'floor '+str(pos)
            if d>90:
                assert t<22,'stalled '+str(index)+' '+str(pos)
                return
            pc.stop_movement();r['walk'][-1].update(seconds=t,remaining_cm=d);stage('capture');return
        if state=='capture':
            if t<1:return
            origin=p.get_component_by_class(u.CameraComponent).get_world_location()
            hits=[]
            for z in [25,70]:
                hit=u.SystemLibrary.line_trace_single(world,origin,p.get_actor_location()+u.Vector(0,0,z),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p],u.DrawDebugTrace.NONE,True)
                hits.append(str(hit.to_tuple()) if hit else '')
            r['camera'].append(dict(index=index,hits=hits));shot(('visual_%02d' if visual else 'route_%02d')%index);stage('captured');return
        if state=='captured':
            if t<1:return
            index+=1
            if index<len(route):stage('prepare');return
            p.get_component_by_class(u.SpringArmComponent).target_arm_length=1800;stage('overview');return
        if state=='overview':
            if t<2:return
            shot('boss_overview');stage('done');return
        if state=='done':
            if t<2:return
            r['blocked']=[c['index'] for c in r['camera'] if any(c['hits'])];finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
