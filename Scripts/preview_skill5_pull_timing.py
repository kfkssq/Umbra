"""Review-only B entry / C drag clips, real control movement; no production binding."""
import unreal as u,time,json,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill5PullTimingReview';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;L=u.UmbraSkillEditorLibrary;R=u.UmbraEnemyRecoveryEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
duration=d.recovery_vanish_time/max(.01,d.play_rate)
frames=math.ceil((duration+.4)*30)
clips={};report={'cases':[],'production_binding':False,'recording':False}
def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)
for kind,prefix in [('DarkKnight','DK'),('Skeleton','SK')]:
    root='/Game/Enemies/'+kind
    b=u.load_asset(root+'/Animation/A_'+prefix+'_Knockback')
    c=u.load_asset(root+'/Animation/A_'+prefix+'_RecoilBack'+('Matched' if prefix=='SK' else ''))
    idle=u.load_asset('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle' if prefix=='SK' else '/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Idle_Alert')
    assert b and c and idle
    path=root+'/Review/Pull/A_'+prefix+'_DragSkill5Review'
    clip=u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(path.rsplit('/',1)[1],path.rsplit('/',1)[0],c)
    bp=u.load_asset(root+'/BP_'+('KnightNormal' if prefix=='DK' else 'SkeletonNormal'))
    sample_actor=actors.spawn_actor_from_class(bp.generated_class(),u.Vector(4000,4000,100))
    component=sample_actor.mesh
    bones=[component.get_bone_name(i) for i in range(component.get_num_bones())]
    assert len(bones)>20
    actors.destroy_actor(sample_actor)
    ctl=clip.controller
    ctl.open_bracket('Build isolated B to C drag preview')
    ctl.set_frame_rate(u.FrameRate(numerator=30,denominator=1))
    ctl.set_number_of_frames(u.FrameNumber(value=frames))
    for bone in bones:
        p=[];q=[];s=[]
        def pose(a,t):return u.AnimationLibrary.get_bone_pose_for_time(a,bone,t,False)
        rest=pose(idle,0)
        for frame in range(frames+1):
            t=frame/30.
            if t<.1: v=u.MathLibrary.t_lerp(rest,pose(b,.1+t),smooth(t/.1))
            elif t<.24:v=pose(b,.2+(t-.1)*.7)
            elif t<.4:v=u.MathLibrary.t_lerp(pose(b,.298),pose(c,.25),smooth((t-.24)/.16))
            elif t<duration:v=pose(c,.25+.025*math.sin((t-.4)*math.pi*2))
            else:v=u.MathLibrary.t_lerp(pose(c,.25),rest,smooth((t-duration)/.4))
            if str(bone)=='root':v=u.Transform()
            p.append(v.translation);q.append(v.rotation);s.append(v.scale3d)
        ctl.add_bone_curve(bone)
        assert ctl.set_bone_track_keys(bone,p,q,s),str(bone)
    ctl.close_bracket()
    clip.set_editor_property('enable_root_motion',False)
    assert E.save_loaded_asset(clip,False)
    clips[kind]=clip
report['duration']=duration
report['authoring']='B .24s, blend to C by .4s, hold until player ascent, then recover .4s'
report['clips']={k:v.get_path_name() for k,v in clips.items()}
(out/'assets.json').write_text(json.dumps(report,indent=2))
camera_pos=u.Vector(1000,-1350,900)
cam=actors.spawn_actor_from_class(u.CameraActor,camera_pos,u.MathLibrary.find_look_at_rotation(camera_pos,u.Vector(100,0,150)))
cam.set_actor_label('Skill5TimingReviewCamera');cam.get_component_by_class(u.CameraComponent).set_field_of_view(48.)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
old_duration=d.recovery_pull_duration
# Audio schedules from this field; match the actual ability's reviewed ascent clock.
d.set_editor_property('recovery_pull_duration',duration)
began=time.monotonic();stage='start';case=-1;abps={};cooldown=None;review_cvar=None

def now():return u.GameplayStatics.get_time_seconds(world)
def cc(e):return e.get_component_by_class(u.UmbraEnemyControlComponent)
def save(): (out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def finish(err=''):
    global stage
    report['error']=err
    if err and 'row' in globals():report['failed_case']=row
    save()
    if cooldown is not None:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cooldown))
    if review_cvar is not None:u.SystemLibrary.execute_console_command(world,'umbra.Review.RecoveryPullTiming '+str(review_cvar))
    d.set_editor_property('recovery_pull_duration',old_duration)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    stage='finished';u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
def setup():
    global case,stamp,stage,row,clip_started,restored
    case+=1;L.prepare_skill_test(world)
    player.set_actor_location(u.Vector(0,0,110),False,True)
    player.set_actor_hidden_in_game(False)
    assert L.configure_element_school_test(player,4,-1)
    for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):
        a.set_editor_property('ai_behavior_enabled',False);a.set_actor_location(u.Vector(6000,6000,110),False,True)
    for i,e in enumerate(targets):
        e.mesh.set_anim_instance_class(abps[i]);e.set_actor_tick_enabled(True)
        e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
        for key,val in [('Health',10000.),('HealthRegen',0.),('MaxToughness',100.),('Toughness',0.)]:assert L.set_skill_test_attribute(e,key,val)
        e.set_actor_location(u.Vector(350 if i==0 else -530,-120+i*240,110),False,True)
        e.set_actor_rotation(u.Rotator(pitch=0,yaw=[180,0,90,45][case%4],roll=0),False)
    clip_started={};restored=set()
    row={'case':case,'facing':[180,0,90,45][case%4],'samples':[],'events':{},'peak_horizontal_speed':[0.,0.]}
    stamp=now();stage='settle'
def tick(dt):
    global stage,world,player,targets,pc,cam,stamp,cast_stamp,aim,cooldown,review_cvar,previous_positions,previous_time,land_stamp
    try:
        if time.monotonic()-began>600:finish();return
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            cooldown=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            review_cvar=u.SystemLibrary.get_console_variable_int_value('umbra.Review.RecoveryPullTiming')
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
            u.SystemLibrary.execute_console_command(world,'umbra.Review.RecoveryPullTiming 1')
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 85')
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            targets=[next(e for e in enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C']]
            for i,e in enumerate(targets):abps[i]=e.mesh.get_anim_instance().get_class()
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='Skill5TimingReviewCamera')
            pc=u.GameplayStatics.get_player_controller(world,0)
            aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
            u.WidgetLayoutLibrary.remove_all_widgets(world)
            (out/'ready.json').write_text(json.dumps({'ready':True,'real_slot':5,'duration':duration,'recording':False}))
            setup();return
        if not level.is_in_play_in_editor():finish();return
        pc.set_view_target_with_blend(cam,0)
        if stage=='settle':
            if now()-stamp<1:return
            assert L.inject_skill_test_input(player,4),'slot5 activation'
            cast_stamp=now();stamp=now();previous_time=now();previous_positions=[e.get_actor_location() for e in targets]
            row['start_hp']=[L.read_test_attribute(e,'Health') for e in targets]
            stage='cast';return
        t=now()-cast_stamp
        if stage=='cast':
            states=[str(cc(e).state) for e in targets]
            for i,e in enumerate(targets):
                if 'PULLED' in states[i]:
                    if i not in clip_started:
                        e.mesh.play_animation(clips[['DarkKnight','Skeleton'][i]],False);clip_started[i]=now();row['events']['pull_start_'+str(i)]=t
                    delta=e.get_actor_location()-previous_positions[i]
                    speed=math.hypot(delta.x,delta.y)/max(.001,now()-previous_time)
                    row['peak_horizontal_speed'][i]=max(row['peak_horizontal_speed'][i],speed)
                elif i in clip_started and 'pull_end_'+str(i) not in row['events']:
                    row['events']['pull_end_'+str(i)]=t
                    assert abs(t-duration)<.16,'pull end not aligned with ascent'
                if i in clip_started and i not in restored and ('PULLED' not in states[i]):
                    # Hold through ascent, recover while player is above; release immediately for hit/launch states.
                    if now()-clip_started[i]>=duration+.4 or ('NONE' not in states[i]):
                        e.mesh.set_anim_instance_class(abps[i]);restored.add(i)
                if 'AIRBORNE' in states[i]:row['events'].setdefault('eruption_launch_'+str(i),t)
            previous_positions=[e.get_actor_location() for e in targets];previous_time=now()
            if not row['samples'] or t-row['samples'][-1]['t']>.1:
                row['samples'].append(dict(t=t,player_z=player.get_actor_location().z,states=states,enemy_positions=[[e.get_actor_location().x,e.get_actor_location().y,e.get_actor_location().z] for e in targets]))
            if player.get_actor_location().z>1000:row['events'].setdefault('player_in_sky',t)
            if aim.is_targeting():
                row['events'].setdefault('aim_ready',t)
                if t-row['events']['aim_ready']>.6 and 'confirmed' not in row['events']:
                    aim.set_component_tick_enabled(False)
                    assert aim.update_target_location(u.Vector(0,0,0))
                    key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);L.inject_target_pointer(player,key,False)
                    row['events']['confirmed']=t
            lava=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava)
            if lava:row['events'].setdefault('landing',t)
            if t>14:
                assert len(clip_started)==2
                assert all(x<=265 for x in row['peak_horizontal_speed']),str(row['peak_horizontal_speed'])
                assert 'landing' in row['events'] and 'player_in_sky' in row['events'],row['events']
                assert all('eruption_launch_'+str(i) in row['events'] for i in range(2)),row['events']
                assert all(L.read_test_attribute(e,'Health')<row['start_hp'][i] for i,e in enumerate(targets))
                assert all(not cc(e).is_controlled() for e in targets) and not lava
                row['passed']=True;report['cases'].append(row);report['cases']=report['cases'][-4:];save()
                aim.set_component_tick_enabled(True);stamp=now();stage='rest'
        if stage=='rest' and now()-stamp>2:setup()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
