"""PIE stability, real attribute changes, switch/reopen, and player HUD palette."""
import unreal as u,json,time,traceback,runpy
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/PartyTemplateReview'
runpy.run_path(str(root/'Scripts/configure_player_bar_colors.py'))
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'stable_samples':[]};stage=0;start=stamp=time.monotonic()
def check(value,label):
    assert value,label
    report['checks'].append(label)
def entries():
    hud=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True) if w.get_class().get_name()=='WBP_CombatHUD_C')
    return [lib.find_presentation_widget(hud,'PartyCharacter'+str(i)) for i in range(2)]
def mats(entry):
    return [lib.find_presentation_widget(entry,n).get_editor_property('DynamicMaterial') for n in ['W_ProgressBar_Parent','W_ProgressBar_Parent_C_0']]
def check_palette():
    for name,color in [('WBP_PlayerHealthBar_C','Green'),('WBP_PlayerResourceBar_C','Blue')]:
        widget=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,False) if w.get_class().get_name()==name and w.get_owning_player()==pc)
        bar=lib.find_presentation_widget(widget,'W_ProgressBar_Red')
        check(bar.get_editor_property('ProgressBarMaterial').get_name()=='Mat_GUI_ProgressBar_'+color,name+' uses '+color)
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'bar-stability.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,stamp,world,pc,initial,expected_resource
    try:
        assert time.monotonic()-start<150,'timeout'
        elapsed=time.monotonic()-stamp
        if stage==0:level.editor_request_begin_play();stage=1;return
        if stage==1 and level.is_in_play_in_editor() and time.monotonic()-start>15:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            lib.prepare_skill_test(world)
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            lib.set_skill_test_attribute(pawn,'HealthRegen',0.)
            lib.set_skill_test_attribute(pawn,'ResourceRegen',0.)
            check_palette();initial=mats(entries()[0]);stage=2;stamp=time.monotonic()
        elif stage==2 and elapsed>3:
            values=[m.get_scalar_parameter_value('FluidEdgeGlowIntensity') for m in initial]
            report['stable_samples'].append(values)
            check(max(abs(v) for v in values)<.01,'unchanged bars settle without periodic pulse')
            if len(report['stable_samples'])<40:return
            check(mats(entries()[0])==initial,'material instances remain stable')
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            lib.set_skill_test_attribute(pawn,'Health',lib.read_test_attribute(pawn,'MaxHealth')*.5)
            expected_resource=initial[1].get_scalar_parameter_value('Value')*.25
            check(lib.set_skill_test_attribute(pawn,'Resource',lib.read_test_attribute(pawn,'Resource')*.25),'set resource fixture to quarter of current value')
            stage=3;stamp=time.monotonic()
        elif stage==3 and elapsed>.35:
            check(abs(initial[0].get_scalar_parameter_value('Value')-.5)<.001,'health change updates fill')
            check(abs(initial[1].get_scalar_parameter_value('Value')-expected_resource)<.001,'resource change updates fill proportionally')
            check(initial[0].get_scalar_parameter_value('FluidEdgeGlowIntensity')>.05,'real change still gives original pulse')
            stage=4;stamp=time.monotonic()
        elif stage==4 and elapsed>3:
            check(max(abs(m.get_scalar_parameter_value('FluidEdgeGlowIntensity')) for m in initial)<.01,'change pulse settles instead of restarting')
            pc.toggle_character_menu();pc.toggle_character_menu()
            check(pc.switch_to_character(1),'switch to Rogue')
            stage=5;stamp=time.monotonic()
        elif stage==5 and elapsed>3:
            check_palette()
            check(pc.switch_to_character(0),'switch back')
            stage=6;stamp=time.monotonic()
        elif stage==6 and elapsed>3:
            check(abs(mats(entries()[0])[0].get_scalar_parameter_value('Value')-.5)<.001,'rebuilt bars restore retained health')
            check(max(abs(m.get_scalar_parameter_value('FluidEdgeGlowIntensity')) for m in mats(entries()[0]))<.01,'rebuilt bars also settle')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'hud-green-blue-fixed.png').as_posix()+'" -nosuffix')
            stage=7;stamp=time.monotonic()
        elif stage==7 and elapsed>2:finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
