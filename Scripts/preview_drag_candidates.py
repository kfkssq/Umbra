"""Read and display existing source candidates. No asset/map saves or control binding."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DragCandidates';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
origin=u.Vector(3000,3000,0)
camera_pos=origin+u.Vector(0,-1600,1100)
camera=actors.spawn_actor_from_class(u.CameraActor,camera_pos,u.MathLibrary.find_look_at_rotation(camera_pos,origin+u.Vector(0,0,75)))
camera.set_actor_label('DragCandidateCamera');camera.get_component_by_class(u.CameraComponent).set_field_of_view(46)
specs=[('A','RecoilFront',.22),('B','Knockback',.3),('C','RecoilBack',.25)]
report={'candidates':[],'saved_assets':False};poses={}
for row,(kind,prefix,enemy_name) in enumerate([('DarkKnight','DK','KnightNormal'),('Skeleton','SK','SkeletonNormal')]):
    bp=u.load_asset('/Game/Enemies/'+kind+'/BP_'+enemy_name);assert bp
    for col,(letter,suffix,t) in enumerate(specs):
        clip_path='/Game/Enemies/'+kind+'/Animation/A_'+prefix+'_'+suffix+('Matched' if kind=='Skeleton' and suffix.startswith('Recoil') else '')
        clip=u.load_asset(clip_path);assert isinstance(clip,u.AnimSequence),clip_path
        actor=actors.spawn_actor_from_class(bp.generated_class(),origin+u.Vector((1-col)*400,(row-.5)*430,95),u.Rotator(pitch=0,yaw=-90,roll=0))
        actor.set_actor_label('DragCandidate_'+letter+'_'+prefix);actor.set_editor_property('ai_behavior_enabled',False)
        mesh=actor.mesh.get_skeletal_mesh_asset();clip_skeleton=clip.get_editor_property('skeleton');assert mesh and mesh.skeleton==clip_skeleton
        assert clip.get_editor_property('additive_anim_type')==u.AdditiveAnimationType.AAT_NONE
        poses[actor.get_actor_label()]=(clip,t)
        data=dict(candidate=letter,kind=kind,clip=clip_path,seconds=clip.get_play_length(),pose_time=t,skeleton=clip_skeleton.get_path_name(),root_motion=clip.get_editor_property('enable_root_motion'),samples=[])
        for j in range(11):
            stamp=clip.get_play_length()*j/10;cache={}
            def bone(name):
                if name not in cache:
                    local=u.AnimationLibrary.get_bone_pose_for_time(clip,name,stamp,False)
                    parent=str(actor.mesh.get_parent_bone(name))
                    cache[name]=u.MathLibrary.compose_transforms(local,bone(parent)) if parent!='None' else local
                return cache[name]
            data['samples'].append(dict(time=stamp,bones={b:[bone(b).translation.x,bone(b).translation.y,bone(b).translation.z] for b in ['pelvis','head','foot_l','foot_r']}))
        report['candidates'].append(data)
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
began=time.monotonic();stage='start';live=[]
def finish(error=''):
    report['error']=error;(out/'preview.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,world,pc,cam,stamp
    try:
        if time.monotonic()-began>300:finish();return
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            if not pc:return
            for actor in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
                label=actor.get_actor_label()
                if isinstance(actor,u.Character) and label not in poses:
                    for mesh in actor.get_components_by_class(u.MeshComponent):mesh.set_visibility(False,True)
                    actor.set_actor_hidden_in_game(True)
                if not isinstance(actor,u.UmbraEnemyCharacter):continue
                actor.set_editor_property('ai_behavior_enabled',False)
                if label not in poses:continue
                actor.set_actor_tick_enabled(False);actor.character_movement.disable_movement()
                for widget in actor.get_components_by_class(u.WidgetComponent):widget.set_visibility(False)
                clip,t=poses[label];actor.mesh.play_animation(clip,False);actor.mesh.set_position(t,False);actor.mesh.set_play_rate(0.)
                live.append((actor,clip))
            assert len(live)==6
            u.WidgetLayoutLibrary.remove_all_widgets(world)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='DragCandidateCamera')
            pc.set_view_target_with_blend(cam,0)
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            stamp=time.monotonic();stage='still';return
        if not level.is_in_play_in_editor():finish();return
        pc.set_view_target_with_blend(cam,0)
        if stage=='still' and time.monotonic()-stamp>3:
            u.SystemLibrary.execute_console_command(world,'HighResShot 1920x1280 filename="'+(out/'candidates.png').as_posix()+'"')
            stamp=time.monotonic();stage='resume'
        if stage=='resume' and time.monotonic()-stamp>2:
            for actor,clip in live:actor.mesh.play_animation(clip,True);actor.mesh.set_play_rate(.65)
            (out/'ready.json').write_text(json.dumps({'ready':True,'wall':time.time(),'columns':['A','B','C'],'front':'Knight','back':'Skeleton','play_rate':.65}),encoding='utf-8')
            stage='live'
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
