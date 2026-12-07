"""PIE camera clearance probes near walls and pillars; teleports are explicitly probe-only."""
import unreal as u
import json,sys,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from dungeon_greybox_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonGreybox'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level(MAP)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
samples=[]
for name,x,y,sx,sy in ROOMS:
    for ox,oy in [(-sx/2+140,0),(sx/2-140,0),(0,-sy/2+140),(0,sy/2-140)]:
        samples.append((name,x+ox,y+oy))
for i,(x,y) in enumerate(PILLARS):samples.append(('Pillar%02d'%i,x+140,y))
result={'samples':[]}
began=time.monotonic();state='start';world=p=None;index=0;stamp=0
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    result.update(result='failed' if error else 'passed',error=error)
    (out/'camera.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global state,world,p,index,stamp
    try:
        assert time.monotonic()-began<160,'camera probe timeout'
        if state=='start':
            if time.monotonic()-began<4:return
            level.editor_request_begin_play();state='wait';return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or u.GameplayStatics.get_time_seconds(world)<4:return
            result['camera_cm']=p.get_component_by_class(u.SpringArmComponent).target_arm_length
            state='place'
        if state=='place':
            name,x,y=samples[index]
            p.set_actor_location(u.Vector(x,y,92),False,True)
            stamp=time.monotonic();state='probe';return
        if state=='probe':
            if time.monotonic()-stamp<.8:return
            name,x,y=samples[index]
            origin=p.get_component_by_class(u.CameraComponent).get_world_location()
            blocked=[]
            for z in (25,70):
                hit=u.SystemLibrary.line_trace_single(world,origin,p.get_actor_location()+u.Vector(0,0,z),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p],u.DrawDebugTrace.NONE,True)
                if hit is not None:blocked.append(z)
            result['samples'].append({'name':name,'xy':[x,y],'blocked_heights':blocked})
            if blocked or index in [0,8,24,28]:
                u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('camera_%02d.png'%index)).as_posix()+'" -nosuffix')
            index+=1
            if index<len(samples):state='place';return
            stamp=time.monotonic();state='finish';return
        if state=='finish' and time.monotonic()-stamp>1:
            failures=[s for s in result['samples'] if s['blocked_heights']]
            finish('Occluded samples: '+str(len(failures)) if failures else '')
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
