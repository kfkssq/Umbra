"""Observe an already running, rendered PIE session for 90s. No cheats or skill injection.
Play normally: poison->direct fire, then cold until actual freeze. Captures every 0.1s
while a new elemental presentation exists, plus pre/post frames. Requires human sequence review.
"""
import unreal as u
import time, json, traceback
from pathlib import Path

out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/C_Elements/IntegrationEvidence/RealCombat'
out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.is_in_play_in_editor(), 'Start normal rendered PIE, then run this observer'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
began=time.monotonic(); last=0.; frame=0; tail=0.; seen=set()
report={'mode':'normal_gameplay_observer','frames':[],'actors':[],
        'visual_acceptance':'pending human continuous sequence review','audition':'not automatically verified'}
u.EditorPythonScripting.set_keep_python_script_alive(True)

def finish(error=''):
    report.update(error=error,elapsed=time.monotonic()-began)
    (out/'capture.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.log('ELEMENTAL_CAPTURE_FINISHED: capture evidence is not automatic visual acceptance')

def tick(dt):
    global last,frame,tail
    try:
        now=time.monotonic();elapsed=now-began
        if elapsed>90 or not level.is_in_play_in_editor():finish();return
        actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraElementalVisual)
        if actors:tail=now+1.
        for actor in actors:
            name=actor.get_name()
            if name not in seen:
                seen.add(name);report['actors'].append({'name':name,'class':actor.get_class().get_name(),'at':elapsed})
        # 10fps PNG sequences preserve entry/hold/exit timing; also capture quiet context each second.
        interval=.1 if actors or now<tail else 1.
        if now-last<interval:return
        last=now;frame+=1
        filename='frame_%05d.png'%frame
        u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/filename).as_posix()+'" -nosuffix')
        report['frames'].append({'image':filename,'at':elapsed,'visuals':[a.get_name() for a in actors]})
    except Exception:finish(traceback.format_exc())

handle=u.register_slate_post_tick_callback(tick)
