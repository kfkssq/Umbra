"""One real slot-5 cast with active enemy AI; recording is externally gated."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Enemies/DarkKnight/Maps/L_DarkKnightEncounter')
assert u.UmbraSkillEditorLibrary.configure_lab_navigation(editor.get_editor_world())
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for actor in actors.get_all_level_actors():
    if isinstance(actor,u.UmbraEnemyCharacter):actor.set_editor_property('ai_behavior_enabled',False)
    if isinstance(actor,u.UmbraEnemySpawner):actor.set_editor_property('spawn_on_begin_play',False)
origin=u.Vector(-500,0,95)
for kind,name,y in [('DarkKnight','KnightNormal',-260),('Skeleton','SkeletonNormal',260)]:
    bp=u.load_asset('/Game/Enemies/'+kind+'/BP_'+name)
    enemy=actors.spawn_actor_from_class(bp.generated_class(),origin+u.Vector(850,y,0))
    assert enemy;enemy.set_editor_property('ai_behavior_enabled',False)
pos=origin+u.Vector(1100,-1350,1100)
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,pos,u.MathLibrary.find_look_at_rotation(pos,origin+u.Vector(250,0,10)))
camera.set_actor_label('AIPullReviewCamera');camera.get_component_by_class(u.CameraComponent).set_field_of_view(44.)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
L=u.UmbraSkillEditorLibrary;began=time.monotonic();wall_start=time.time();stage='start';report={'samples':[]};last=0
def finish(error=''):
    report['error']=error;(out/'ai-pull.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,world,player,targets,pc,cam,stamp,last
    try:
        assert time.monotonic()-began<240,'recording timeout'
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            targets=[next(e for e in enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C']]
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False)
                if e not in targets:e.set_actor_location(origin+u.Vector(6000,6000,0),False,True)
            player.set_actor_location(origin,False,True)
            player.set_actor_rotation(u.Rotator(pitch=0,yaw=0,roll=0),False)
            for i,e in enumerate(targets):
                e.set_actor_location(origin+u.Vector(850,-260+i*520,0),False,True)
                controller=e.get_controller();assert controller
                controller.un_possess();controller.possess(e)
                e.set_actor_tick_enabled(True);e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                kind=['DarkKnight','Skeleton'][i]
                e.mesh.set_anim_instance_class(u.load_class(None,'/Game/Enemies/'+kind+'/Review/Pull/ABP_PullSluggish.ABP_PullSluggish_C'))
                assert L.set_skill_test_attribute(e,'Toughness',0.)
            pc=u.GameplayStatics.get_player_controller(world,0)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='AIPullReviewCamera')
            pc.set_view_target_with_blend(cam,0)
            u.WidgetLayoutLibrary.remove_all_widgets(world)
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            for e in targets:e.set_editor_property('ai_behavior_enabled',True)
            stamp=u.GameplayStatics.get_time_seconds(world);stage='preflight';return
        pc.set_view_target_with_blend(cam,0)
        if stage=='preflight':
            if all(e.get_velocity().length()>10 for e in targets):
                for i,e in enumerate(targets):
                    e.set_editor_property('ai_behavior_enabled',False);e.get_controller().stop_movement();e.character_movement.stop_movement_immediately()
                    e.set_actor_location(origin+u.Vector(850,-260+i*520,0),False,True)
                    controller=e.get_controller();controller.un_possess();controller.possess(e)
                (out/'ai-ready.json').write_text(json.dumps({'ready':True,'wall':wall_start,'ai_movement_verified':True}),encoding='utf-8')
                stage='ready';return
            assert u.GameplayStatics.get_time_seconds(world)-stamp<15,'AI navigation preflight failed'
            return
        if stage=='ready':
            flag=out/'ai-record.go'
            if flag.exists() and flag.stat().st_mtime>wall_start:
                stamp=u.GameplayStatics.get_time_seconds(world);stage='run'
                for e in targets:e.set_editor_property('ai_behavior_enabled',True)
            return
        t=u.GameplayStatics.get_time_seconds(world)-stamp
        if stage=='run':
            if t-last>.05:
                last=t
                report['samples'].append(dict(t=t,enemies=[dict(ai=str(e.get_controller().state),speed=e.get_velocity().length(),x=e.get_actor_location().x,y=e.get_actor_location().y,control=str(e.get_component_by_class(u.UmbraEnemyControlComponent).state),rate=e.mesh.get_anim_instance().get_editor_property('pull_play_rate')) for e in targets]))
            if t>1.2 and not report.get('cast'):
                assert L.inject_skill_test_input(player,4);report['cast']=t
            if t>2.5 and not report.get('cancel'):
                L.interrupt_skill_test(player,False);report['cancel']=t
            if t>8:
                for i in range(2):
                    assert any('CHASING' in s['enemies'][i]['ai'] and s['enemies'][i]['speed']>10 for s in report['samples'] if s['t']<1.2),'AI did not chase'
                    assert any('PULLED' in s['enemies'][i]['control'] for s in report['samples']),'enemy not pulled'
                    assert any(('CHASING' in s['enemies'][i]['ai'] or 'ATTACKING' in s['enemies'][i]['ai']) for s in report['samples'] if s['t']>3),'AI did not resume'
                report['validated']=True;stage='hold';last=time.monotonic()
        if stage=='hold' and time.monotonic()-last>5:finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
