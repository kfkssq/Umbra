"""Transient PIE previews of existing assets; no selection or binding is saved."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PartyTemplateReview'/'Effects'
out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
items=[('A-Psionic','/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_Psionic'),
       ('B-DarkMagic','/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_DarkMagic'),
       ('C-Wind','/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Dash_Wind')]
report={'candidates':items,'scale':0.65}
stage=0;start=time.monotonic();stamp=0;index=0;frame=0;fx=None;warm=[]
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'review.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,world,player,stamp,index,frame,fx
    try:
        assert time.monotonic()-start<150,'timeout'
        if stage==0:level.editor_request_begin_play();stage=1;return
        if stage==1:
            if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            u.UmbraSkillEditorLibrary.prepare_skill_test(world)
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            for _,path in items:
                system=u.load_asset(path);assert system
                u.UmbraSurvivalTestLibrary.inspect_niagara_sources(system)
                warm.append(u.NiagaraFunctionLibrary.spawn_system_at_location(world,system,player.get_actor_location()+u.Vector(0,0,-5000),u.Rotator(),u.Vector(1,1,1),False,True))
            stage=2;stamp=time.monotonic();return
        if stage==2:
            if time.monotonic()-stamp<(8 if index==0 else 2):return
            for component in warm:
                if component:component.destroy_component(component)
            warm.clear()
            if index>=len(items):finish();return
            name,path=items[index]
            fx=u.NiagaraFunctionLibrary.spawn_system_at_location(world,u.load_asset(path),player.get_actor_location()+u.Vector(0,0,-90),u.Rotator(),u.Vector(.65,.65,.65),False,True)
            assert fx
            stamp=u.GameplayStatics.get_time_seconds(world);frame=0;stage=3
        elif stage==3:
            elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
            if frame<3 and elapsed>=[.12,.3,.6][frame]:
                name=items[index][0]+'-'+str(frame)
                assert u.UmbraSurvivalTestLibrary.capture_survival_viewport(player,str(out/(name+'.png')))
                frame+=1
            if elapsed>1.8:
                fx.destroy_component(fx);fx=None;index+=1;stage=2;stamp=time.monotonic()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
