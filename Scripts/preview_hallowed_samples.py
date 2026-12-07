"""Capture assembly and gameplay views, then walk each isolated sample. No asset saves."""
import unreal as u,json,sys,time,math,traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from hallowed_samples_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSamples'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);L=u.UmbraSkillEditorLibrary
assert level.load_level(MAP)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'samples':[],'checks':[]};state='warm';started=stamp=time.monotonic();busy=False;index=leg=0;world=p=pc=arm=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,n):
    assert v,n
    r['checks'].append(n)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic();(out/'live.json').write_text(json.dumps(dict(stage=s,sample=index,leg=leg)),encoding='utf8')
def shot(n):
    u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(out/(n+'.png')).as_posix()+'"')
def camera_probe(n):
    origin=p.get_component_by_class(u.CameraComponent).get_world_location();hits=[]
    for z in [25,70]:
        hit=u.SystemLibrary.line_trace_single(world,origin,p.get_actor_location()+u.Vector(0,0,z),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p],u.DrawDebugTrace.NONE,True)
        hits.append(str(hit.to_tuple()) if hit else '')
    r['samples'][-1].setdefault('camera',[]).append(dict(point=n,hits=hits))
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,elapsed=time.monotonic()-started)
    (out/'preview.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,index,leg,world,p,pc,arm
    if busy:return
    busy=True
    try:
        assert time.monotonic()-started<500,'preview timeout'
        t=time.monotonic()-stamp
        if state=='warm':
            if t<12:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or t<18:return
            pc=p.get_controller();arm=p.get_component_by_class(u.SpringArmComponent)
            r['player']=p.get_class().get_path_name();r['original_arm']=arm.target_arm_length
            stage('place');return
        sample=SAMPLES[index]
        if state=='place':
            pc.stop_movement();p.set_actor_location(u.Vector(*sample['view'],100),False,True)
            arm.target_arm_length=sample['camera'];leg=0
            r['samples'].append(dict(id=sample['id'],walk=[]))
            stage('assembly');return
        if state=='assembly':
            if t<3:return
            shot(sample['id']+'_assembly');stage('assembly_capture');return
        if state=='assembly_capture':
            if t<1:return
            check((out/(sample['id']+'_assembly.png')).exists(),'assembly image '+sample['id'])
            arm.target_arm_length=r['original_arm'];stage('gameplay');return
        if state=='gameplay':
            if t<2:return
            shot(sample['id']+'_gameplay');camera_probe('review');stage('gameplay_capture');return
        if state=='gameplay_capture':
            if t<1:return
            check((out/(sample['id']+'_gameplay.png')).exists(),'gameplay image '+sample['id'])
            p.set_actor_location(u.Vector(*sample['spawn'],100),False,True);stage('walk_prepare');return
        if state=='walk_prepare':
            if t<1:return
            dest=u.Vector(*sample['walk'][leg],0);path=L.get_lab_navigation_path(p,dest)
            r['samples'][-1]['walk'].append(dict(target=sample['walk'][leg],path_points=len(path)))
            check(bool(path),'complete path '+sample['id']+str(leg))
            u.AIHelperLibrary.simple_move_to_location(pc,dest);stage('walk');return
        if state=='walk':
            dest=sample['walk'][leg];pos=p.get_actor_location();d=math.hypot(pos.x-dest[0],pos.y-dest[1])
            assert 40<pos.z<250,'floor support '+str(pos)
            if d>90:
                assert t<20,'stalled '+sample['id']+str(leg)+' '+str(pos)
                return
            pc.stop_movement();r['samples'][-1]['walk'][-1].update(seconds=t,remaining_cm=d)
            stage('settle');return
        if state=='settle':
            if t<.8:return
            camera_probe('walk'+str(leg));leg+=1
            if leg<len(sample['walk']):stage('walk_prepare');return
            index+=1
            if index<len(SAMPLES):stage('place');return
            # Store any occlusion findings for targeted visual fixes instead of hiding whole walls blindly.
            r['blocked_samples']=[s['id'] for s in r['samples'] if any(any(c['hits']) for c in s.get('camera',[]))]
            finish();return
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
