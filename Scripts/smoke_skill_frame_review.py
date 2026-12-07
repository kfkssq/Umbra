"""Rendered PIE visual-study checks, not gameplay cooldown validation. No asset saves."""
import unreal as u,json,time,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SkillFrameReview';out.mkdir(exist_ok=True)
lib=u.UmbraSkillFrameReviewLibrary;find=u.UmbraSkillEditorLibrary.find_presentation_widget
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};began=time.monotonic();stamp=began;board=world=None;flashes=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(value,label):
    assert value,label
    state['checks'].append(label)
def setstage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def slot(i):return find(board,'Review_0_'+str(i))
def image(i,n):return find(slot(i),n)
def mid(i,n):return image(i,n).get_dynamic_material()
def scalar(i,n,p):return mid(i,n).get_scalar_parameter_value(p)
def text(i):return str(find(slot(i),'ReviewCooldownText').get_text())
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    global board,world
    state.update(result='failed' if error else 'passed',error=error,scope='Isolated editor-only simulated state; not GAS gameplay acceptance')
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if board:board.remove_from_parent()
    board=world=None
    if level.is_in_play_in_editor():level.editor_request_end_play()
    setstage('shutdown')
def tick(dt):
    global board,world
    try:
        assert time.monotonic()-began<180,state
        s=state['stage']
        if s=='shutdown':
            if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
            u.unregister_slate_post_tick_callback(callback)
            u.SystemLibrary.quit_editor()
            return
        if s=='start':level.editor_request_begin_play();setstage('wait');return
        if s=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);assert pc
            board=lib.show_review(pc);assert board
            lib.set_board_time(board,2.,False);setstage('initial');return
        if time.monotonic()-stamp<.35:return
        if s=='initial':
            check(abs(scalar(4,'ReviewActiveEdge','Remaining')-2/3)<.001,'Active effect and cooldown use independent ratios')
            check(abs(scalar(4,'ReviewCooldown','Remaining')-.8)<.001 and text(4)=='8','Cooldown mask and integer text')
            check(image(0,'ReviewActiveEdge').get_visibility()==u.SlateVisibility.HIDDEN,'Baseline copy has no new state effects')
            shot('overview');setstage('to-bright');return
        if s=='to-bright':lib.set_board_time(board,0.,False);setstage('bright');return
        if s=='bright':
            check(abs(scalar(1,'ReviewActiveEdge','Intensity')-1)<.001,'Toggle bright phase')
            shot('toggle-bright');setstage('to-dim');return
        if s=='to-dim':lib.set_board_time(board,.6,False);setstage('dim');return
        if s=='dim':
            check(abs(scalar(1,'ReviewActiveEdge','Intensity')-.18)<.001,'Toggle dim phase, still full perimeter')
            check(scalar(1,'ReviewActiveEdge','Remaining')==1.,'Toggle does not consume perimeter')
            shot('toggle-dim');setstage('to-ended');return
        if s=='to-ended':lib.set_board_time(board,3.,False);slot(4).end_review_effect();setstage('ended');return
        if s=='ended':
            check(image(4,'ReviewActiveEdge').get_visibility()==u.SlateVisibility.HIDDEN and text(4)=='7','Early effect end leaves cooldown running')
            lib.set_board_time(board,9.4,False);setstage('last-second');return
        if s=='last-second':
            check(text(3)=='0.6','Subsecond text handles float threshold')
            shot('last-second');setstage('to-almost');return
        if s=='to-almost':lib.set_board_time(board,9.96,False);setstage('almost');return
        if s=='almost':
            check(text(3)=='0.1','No premature 0.0')
            lib.set_board_time(board,10.2,False);setstage('complete');return
        if s=='complete':
            check(image(3,'ReviewCooldown').get_visibility()==u.SlateVisibility.HIDDEN,'Cooldown mask hidden on completion')
            check(image(3,'ReviewActiveEdge').get_visibility()==u.SlateVisibility.HIT_TEST_INVISIBLE,'One completion pulse')
            check(image(5,'ReviewActiveEdge').get_visibility()==u.SlateVisibility.HIDDEN,'Blocked state suppresses ready pulse')
            check(scalar(1,'ReviewActiveEdge','Remaining')==1.,'Toggle still on after simulated cooldown ends')
            slot(1).end_review_effect();check(image(1,'ReviewActiveEdge').get_visibility()==u.SlateVisibility.HIDDEN,'Toggle off removes edge')
            slot(1).set_editor_property('effect_ended',False);lib.set_board_time(board,0.,True);setstage('animated');return
        if s=='animated':
            flashes.append(scalar(1,'ReviewActiveEdge','Intensity'))
            if time.monotonic()-stamp<1.8:return
            check(max(flashes)-min(flashes)>.6,'Actual native tick produces repeating toggle brightness')
            lib.set_board_time(board,2.,False);slot(4).set_editor_property('effect_ended',False);slot(4).refresh_review();shot('final-overview');setstage('done');return
        if s=='done':finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
