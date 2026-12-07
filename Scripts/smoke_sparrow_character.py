"""Rendered, isolated PIE validation; no editor UI automation and no asset saves."""
import unreal as u,json,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueReview'
out.mkdir(parents=True,exist_ok=True)
lib=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'cases':[],'status':'running'}
stage='start';started=time.monotonic();world=player=target=None;case=None;index=0;case_start=0.;interrupted=False
cases=[('primary',-1,None),('rapid',0,None),('penetrate',1,None),('rain',2,None),('rain_cancel_before',2,.15),('rain_cancel_after',2,.65),('rapid_cancel',0,.35),('penetrate_wall',1,None),('penetrate_two',1,None)]
wall=None
second=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def attr(a,n):return lib.read_test_attribute(a,n)
def finish(error=''):
    report.update(status='failed' if error else 'passed',error=error)
    (out/'sparrow-pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(previous[0],previous[1],bool(previous[2]))
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(delta):
    global stage,world,player,target,index,case,case_start,interrupted,wall,second
    try:
        assert time.monotonic()-started<240,'timeout '+stage
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            assert player.get_class().get_name()=='BP_Sparrow_C',player.get_class().get_name()
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
            report['mesh']=player.mesh.get_skeletal_mesh_asset().get_path_name()
            report['anim_class']=player.mesh.get_anim_instance().get_class().get_name()
            stage='next';return
        if stage=='next':
            if index>=len(cases):finish();return
            target=lib.prepare_skill_test(world);assert target,'no test enemy'
            location=player.get_actor_location()
            target.set_actor_location(location+u.Vector(0,550,0),False,True)
            lib.set_skill_test_attribute(target,'DodgeChance',0.)
            lib.set_skill_test_attribute(target,'BlockChance',0.)
            lib.set_skill_test_attribute(target,'Shield',0.)
            lib.set_skill_test_attribute(target,'Toughness',0.)
            name,slot,cancel=cases[index]
            if name=='penetrate_wall':wall=lib.spawn_skill_test_wall(player)
            case={'name':name,'before':attr(target,'Health'),'samples':[],'arrows_max':0}
            case['shield_before']=attr(target,'Shield')
            report['cases'].append(case)
            if name=='penetrate_two':
                second=u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(target);assert second
                second.set_actor_location(location+u.Vector(0,800,0),False,True)
                for key in ['DodgeChance','BlockChance','Shield','Toughness']:lib.set_skill_test_attribute(second,key,0.)
                case['second_before']=attr(second,'Health')
            if slot<0:assert lib.start_audio_test_attack(player,target)
            else:assert lib.activate_sparrow_test_skill(player,slot,target.get_actor_location()-u.Vector(0,0,90)),name+' activation rejected'
            case_start=u.GameplayStatics.get_time_seconds(world);interrupted=False;stage='run';return
        if stage=='run':
            elapsed=u.GameplayStatics.get_time_seconds(world)-case_start
            name,slot,cancel=cases[index]
            if name in ['primary','rapid','penetrate','rain'] and elapsed>=(.7 if name=='rain' else .35 if name=='primary' else .75) and not case.get('captured'):
                case['captured']=u.UmbraSurvivalTestLibrary.capture_survival_viewport(player,str((out/(name+'-gameplay.png')).resolve()))
            arrows=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow)
            case['arrows_max']=max(case['arrows_max'],len(arrows))
            case.setdefault('flight',[])
            for arrow in arrows:
                if len(case['flight'])<18:case['flight'].append({'t':elapsed,'position':str(arrow.get_actor_location())})
            if cancel is not None and elapsed>=cancel and not interrupted:
                lib.interrupt_skill_test(player,name=='rapid_cancel');interrupted=True
            hp=attr(target,'Health')
            if not case['samples'] or hp!=case['samples'][-1]['health']:case['samples'].append({'time':elapsed,'health':hp})
            if elapsed<2.5:return
            case['damage']=case['before']-hp
            if name in ['rain_cancel_before','penetrate_wall']:assert case['damage']==0.,str(case)
            else:assert case['damage']>0.,str(case)
            if second:
                case['second_damage']=case['second_before']-attr(second,'Health')
                assert case['second_damage']>0.,str(case)
                second.destroy_actor();second=None
            if wall:wall.destroy_actor();wall=None
            lib.interrupt_skill_test(player,False)
            index+=1;stage='next'
    except Exception as e:finish(str(e))
handle=u.register_slate_post_tick_callback(tick)
