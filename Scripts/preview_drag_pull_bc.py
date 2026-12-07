"""Review-only B entry / C drag clips, real control movement; no production binding."""
import unreal as u,time,json,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DragPullReview';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;L=u.UmbraSkillEditorLibrary;R=u.UmbraEnemyRecoveryEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
clips={};report={'cases':[],'production_binding':False,'recording':False}
def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)
for kind,prefix in [('DarkKnight','DK'),('Skeleton','SK')]:
    root='/Game/Enemies/'+kind
    b=u.load_asset(root+'/Animation/A_'+prefix+'_Knockback')
    c=u.load_asset(root+'/Animation/A_'+prefix+'_RecoilBack'+('Matched' if prefix=='SK' else ''))
    idle=u.load_asset('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle' if prefix=='SK' else '/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Idle_Alert')
    assert b and c and idle
    path=root+'/Review/Pull/A_'+prefix+'_DragBCReview'
    clip=u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(path.rsplit('/',1)[1],path.rsplit('/',1)[0],c)
    bp=u.load_asset(root+'/BP_'+('KnightNormal' if prefix=='DK' else 'SkeletonNormal'))
    component=u.get_default_object(bp.generated_class()).mesh
    bones=[component.get_bone_name(i) for i in range(component.get_num_bones())]
    ctl=clip.controller
    ctl.open_bracket('Build isolated B to C drag preview')
    ctl.set_frame_rate(u.FrameRate(numerator=30,denominator=1))
    ctl.set_number_of_frames(u.FrameNumber(value=45))
    for bone in bones:
        p=[];q=[];s=[]
        def pose(a,t):return u.AnimationLibrary.get_bone_pose_for_time(a,bone,t,False)
        rest=pose(idle,0)
        for frame in range(46):
            t=frame/30.
            if t<.1: v=u.MathLibrary.t_lerp(rest,pose(b,.1+t),smooth(t/.1))
            elif t<.24:v=pose(b,.2+(t-.1)*.7)
            elif t<.4:v=u.MathLibrary.t_lerp(pose(b,.298),pose(c,.25),smooth((t-.24)/.16))
            elif t<1.:v=pose(c,.25+.035*math.sin((t-.4)/.6*math.pi))
            else:v=u.MathLibrary.t_lerp(pose(c,.25+(c.get_play_length()-.25)*smooth((t-1)/.5)),rest,smooth((t-1.3)/.2))
            if str(bone)=='root':v=u.Transform()
            p.append(v.translation);q.append(v.rotation);s.append(v.scale3d)
        ctl.add_bone_curve(bone)
        assert ctl.set_bone_track_keys(bone,p,q,s),str(bone)
    ctl.close_bracket()
    clip.set_editor_property('enable_root_motion',False)
    assert E.save_loaded_asset(clip,False)
    clips[kind]=clip
report['clips']={k:v.get_path_name() for k,v in clips.items()}
(out/'assets.json').write_text(json.dumps(report,indent=2))
camera_pos=u.Vector(850,-1100,650)
cam=actors.spawn_actor_from_class(u.CameraActor,camera_pos,u.MathLibrary.find_look_at_rotation(camera_pos,u.Vector(0,0,100)))
cam.set_actor_label('DragBCReviewCamera');cam.get_component_by_class(u.CameraComponent).set_field_of_view(42.)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
began=time.monotonic();stage='start';case=-1;abps={}
def now():return u.GameplayStatics.get_time_seconds(world)
def finish(err=''):
    global stage
    report['error']=err;(out/'result.json').write_text(json.dumps(report,indent=2))
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    stage='finished';u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
def setup():
    global case,stamp,stage
    case=(case+1)%4
    for i,e in enumerate(targets):
        e.mesh.set_anim_instance_class(abps[i]);e.set_actor_location(u.Vector(-200,-160+i*320,110),False,True)
        e.set_actor_rotation(u.Rotator(pitch=0,yaw=[0,180,90,45][case],roll=0),False)
    stamp=now();stage='idle'
def tick(dt):
    global stage,world,player,targets,pc,cam,stamp,entry,start_positions
    try:
        if time.monotonic()-began>600:finish();return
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
                abps[i]=e.mesh.get_anim_instance().get_class()
                e.set_actor_tick_enabled(True)
                e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                L.set_skill_test_attribute(e,'Toughness',0.)
                for w in e.get_components_by_class(u.WidgetComponent):w.set_visibility(False)
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.Character):
                if a not in targets:a.set_actor_hidden_in_game(True)
            player.set_actor_location(u.Vector(2000,2000,110),False,True)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='DragBCReviewCamera')
            pc=u.GameplayStatics.get_player_controller(world,0);pc.set_view_target_with_blend(cam,0)
            (out/'ready.json').write_text(json.dumps({'ready':True,'recording':False,'screenshot':False}))
            setup();return
        if not level.is_in_play_in_editor():finish();return
        pc.set_view_target_with_blend(cam,0)
        if stage=='idle' and now()-stamp>1.:
            start_positions=[e.get_actor_location().x for e in targets]
            for i,e in enumerate(targets):
                assert R.begin_pull_review(e,player,u.Vector(400,-160+i*320,0),1.)
                e.mesh.play_animation(clips[['DarkKnight','Skeleton'][i]],False)
            stamp=now();stage='pull';entry={'direction':[0,180,90,45][case],'saw_control':False}
        if stage=='pull':
            if now()-stamp<.8:entry['saw_control']=entry['saw_control'] or all(e.get_component_by_class(u.UmbraEnemyControlComponent).is_controlled() for e in targets)
            if now()-stamp>1.6:
                entry['travel_cm']=[e.get_actor_location().x-start_positions[i] for i,e in enumerate(targets)]
                assert entry['saw_control'] and all(x>100 for x in entry['travel_cm'])
                assert all(not e.get_component_by_class(u.UmbraEnemyControlComponent).is_controlled() for e in targets)
                for i,e in enumerate(targets):e.mesh.set_anim_instance_class(abps[i])
                report['cases'].append(entry);report['cases']=report['cases'][-4:]
                (out/'result.json').write_text(json.dumps(report,indent=2));stamp=now();stage='recover'
        if stage=='recover' and now()-stamp>1.4:setup()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
