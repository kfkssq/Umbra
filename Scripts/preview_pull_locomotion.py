"""Isolated PIE review: four directions, two enemies, no screenshots or production saves."""
import unreal as u,time,json,traceback
sluggish='-SluggishPullPreview' in u.SystemLibrary.get_command_line()
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera_pos=u.Vector(850,-1100,650)
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,camera_pos,u.MathLibrary.find_look_at_rotation(camera_pos,u.Vector(0,0,100)))
camera.set_actor_label('PullReviewCamera');camera.get_component_by_class(u.CameraComponent).set_field_of_view(42.)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
L=u.UmbraSkillEditorLibrary;R=u.UmbraEnemyRecoveryEditorLibrary
began=time.monotonic();stage='start';case=-1;report={'cases':[]};last_sample=0
def now():return u.GameplayStatics.get_time_seconds(world)
def finish(err=''):
    report['error']=err;(out/'preview.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def setup_case():
    global case,stamp,stage
    case+=1
    if case>=4:
        if sluggish:case=0;report['cases']=[]
        else:finish();return
    yaw=[0,180,90,45][case]
    for i,e in enumerate(targets):
        e.set_actor_location(u.Vector(-200,-160+i*320,110),False,True)
        e.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False)
    report['cases'].append({'direction':['forward','backward','side','diagonal'][case],'samples':[]})
    stamp=now();stage='idle'
def tick(dt):
    global stage,world,player,targets,stamp,last_sample,cam,pc
    try:
        assert time.monotonic()-began<300,'preview timeout'
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            L.prepare_skill_test(world)
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 85')
            u.WidgetLayoutLibrary.remove_all_widgets(world)
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False);e.set_actor_location(u.Vector(6000,6000,110),False,True)
            targets=[next(e for e in enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C']]
            for i,e in enumerate(targets):
                kind=['DarkKnight','Skeleton'][i]
                anim_name='ABP_PullSluggish' if sluggish else 'ABP_PullReview'
                e.mesh.set_anim_instance_class(u.load_class(None,'/Game/Enemies/'+kind+'/Review/Pull/'+anim_name+'.'+anim_name+'_C'))
                e.set_actor_tick_enabled(True)
                e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                L.set_skill_test_attribute(e,'Toughness',0.)
                e.set_actor_location(u.Vector(-200,-160+i*320,110),False,True)
                for c in e.get_components_by_class(u.WidgetComponent):c.set_visibility(False)
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.Character):
                if a not in targets:a.set_actor_hidden_in_game(True)
            player.set_actor_location(u.Vector(2000,2000,110),False,True)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='PullReviewCamera')
            pc=u.GameplayStatics.get_player_controller(world,0)
            pc.set_view_target_with_blend(cam,0)
            (out/'ready.json').write_text(json.dumps({'ready':True,'began':began}),encoding='utf-8')
            stamp=time.monotonic();stage='ready';return
        pc.set_view_target_with_blend(cam,0)
        if stage=='ready':
            if sluggish:setup_case();return
            flag=out/'record.go'
            if flag.exists() and flag.stat().st_mtime>began_wall:setup_case()
            return
        if stage=='idle' and now()-stamp>=1.:
            for i,e in enumerate(targets):assert R.begin_pull_review(e,player,u.Vector(400,-160+i*320,0),1.)
            stage='pull'
        if stage=='pull':
            if now()-last_sample>.06:
                last_sample=now()
                report['cases'][-1]['samples'].append([dict(t=now()-stamp,name=e.get_name(),x=e.get_actor_location().x,
                    moving=e.mesh.get_anim_instance().get_editor_property('bPullMoving'),
                    direction=e.mesh.get_anim_instance().get_editor_property('pull_direction'),
                    rate=e.mesh.get_anim_instance().get_editor_property('pull_play_rate')) for e in targets])
            if now()-stamp>=4.:
                rows=report['cases'][-1]['samples']
                for i,e in enumerate(targets):
                    assert any(row[i]['moving'] for row in rows),'No directional gait'
                    assert e.get_actor_location().x>-100,'No pull displacement'
                    assert not e.get_component_by_class(u.UmbraEnemyControlComponent).is_controlled(),'Control did not end'
                setup_case()
    except Exception:finish(traceback.format_exc())
began_wall=time.time()
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
