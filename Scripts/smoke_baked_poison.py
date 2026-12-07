"""Production status lifecycle and nine-enemy GPU check; no screenshots."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PoisonBakedBinding';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
pos=u.Vector(1100,0,1210)
camera=actors.spawn_actor_from_class(u.CameraActor,pos,u.MathLibrary.find_look_at_rotation(pos,u.Vector(0,0,110)));camname=camera.get_name()
L=u.UmbraSkillEditorLibrary;report={'checks':[]};began=time.monotonic();state='start';index=-1
def cards(e):return [c for c in e.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('Umbra.PoisonBaked')]
def check_single(e):
    result=cards(e);assert len(result)==1, len(result)
    assert not [c for c in e.get_components_by_class(u.NiagaraComponent) if c.get_asset() and 'Poison' in c.get_asset().get_name()],'legacy fluid component'
    assert (result[0].get_world_location()-e.get_actor_location()).length()<.1,'attachment position'
    return result[0]
def command(c):u.SystemLibrary.execute_console_command(world,c)
def hit(e,element=7):assert L.apply_elemental_status_test_hit(player,e,1.,element)
def finish(err=''):
    report['error']=err;(out/'smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
    global index,enemy,identity,stamp,state
    index+=1
    if index==len(targets):
        start_crowd();return
    enemy=targets[index];enemy.set_actor_location(u.Vector(0,0,110),False,True)
    hit(enemy);identity=check_single(enemy).get_path_name();stamp=time.monotonic();state='refresh'
def start_crowd():
    global crowd,stamp,state,last_hit
    crowd=normal_knights[:5]+normal_skeletons[:4];assert len(crowd)==9
    for i,e in enumerate(crowd):
        e.set_actor_location(u.Vector((i//3-1)*240,(i%3-1)*240,110),False,True)
        hit(e);check_single(e)
    command('r.GPUCsvStatsEnabled 1');command('r.VSync 0');command('r.ScreenPercentage 100');command('r.DynamicRes.OperationMode 0');command('t.MaxFPS 30')
    stamp=last_hit=time.monotonic();state='crowd_warm'
def tick(dt):
    global state,world,player,targets,normal_knights,normal_skeletons,enemy,stamp,last_hit
    try:
        now=time.monotonic();assert now-began<240,'timeout'
        if state=='start':level.editor_request_begin_play();state='wait';return
        if state=='wait':
            if now-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            L.prepare_skill_test(world)
            all_enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in all_enemies:
                e.set_editor_property('ai_behavior_enabled',False);e.set_actor_location(u.Vector(6000,6000,110),False,True)
                for key,value in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(e,key,value)
            normal_knights=[e for e in all_enemies if e.get_class().get_name()=='BP_KnightNormal_C']
            normal_skeletons=[e for e in all_enemies if e.get_class().get_name()=='BP_SkeletonNormal_C']
            targets=[next(e for e in all_enemies if e.get_class().get_name()==name) for name in ['BP_KnightNormal_C','BP_KnightElite_C','BP_SkeletonNormal_C','BP_SkeletonElite_C']]
            player.set_actor_location(u.Vector(3000,0,110),False,True)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
            u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
            command('t.MaxFPS 30');next_target();return
        if state=='refresh' and now-stamp>1.:
            component=check_single(enemy)
            assert abs(component.get_material(0).get_scalar_parameter_value('Fade')-1.)<.01,'fade'
            for _ in range(3):hit(enemy)
            assert check_single(enemy).get_path_name()==identity,'refresh duplicates'
            enemy.set_actor_location(u.Vector(150,100,110),False,True)
            enemy.set_actor_rotation(u.Rotator(yaw=90),False)
            assert check_single(enemy).get_path_name()==identity
            report['checks'].append(enemy.get_class().get_name()+': fade, refresh reuse, follows movement')
            stamp=now;state='expire';return
        if state=='expire' and now-stamp>enemy.get_editor_property('statuses').get_editor_property('poisoned_duration')+1:
            assert not cards(enemy),'expiry leak'
            hit(enemy);check_single(enemy);hit(enemy,3);assert not cards(enemy),'reaction leak'
            report['checks'].append('natural expiry and poison/fire reaction cleanup')
            enemy.set_actor_location(u.Vector(6000,6000,110),False,True)
            next_target();return
        if state in ['crowd_warm','crowd_sample']:
            if now-last_hit>=1:
                for e in crowd:hit(e);check_single(e)
                last_hit=now
            if state=='crowd_warm' and now-stamp>10:
                command('t.MaxFPS 0');command('csvprofile start');stamp=now;state='crowd_sample'
            elif state=='crowd_sample' and now-stamp>10:
                command('csvprofile stop');command('t.MaxFPS 30');stamp=now;state='death'
                report['checks'].append('nine real skill poisoned enemies, nine cards, zero fluid components')
            return
        if state=='death' and now-stamp>3:
            for e in targets:
                hit(e);check_single(e);L.set_skill_test_attribute(e,'Health',.01);hit(e)
                assert not cards(e),'death leak'
            for e in crowd:
                if u.SystemLibrary.is_valid(e):e.destroy_actor()
            report['checks'].append('death cleanup on all four classes and owner destruction')
            finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
