"""Capture frozen attack poses in the ticking PIE world, not an idle editor viewport."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert L.load_level('/Game/Enemies/CaveTroll/Review/L_CaveTrollGolemReview')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
capture=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,1000))
capture.set_actor_label('TransientPoseCapture')
light=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-25,yaw=-45))
lc=light.get_component_by_class(u.DirectionalLightComponent);lc.set_intensity(10.)
shots=[('Idle','Idle',.25),('Combo','Attack3SwingCombo',.25),('Smash','AttackSwingSmashDown01',.4),('Stomp','AttackPowerStomp01',.35),('Kneel','CriticalHitKneelLoop',.25)]
state=0;index=0;stamp=time.monotonic();report={'shots':[]};start=stamp
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish():
    (out/'pie_render.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    L.editor_request_end_play();u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global state,index,stamp,world,subject,comp,cap,cc,rt
    try:
        now=time.monotonic();assert now-start<180,'render timeout'
        if now-stamp<1.5:return
        if state==0:L.editor_request_begin_play();state=1;stamp=now;return
        if state==1:
            world=editor.get_game_world()
            if not world:return
            subject=None
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
                c=a.get_component_by_class(u.SkeletalMeshComponent)
                if c and c.get_skeletal_mesh_asset() and 'SK_Cave_troll' in c.get_skeletal_mesh_asset().get_path_name():
                    if subject is None:subject=a;comp=c
                    else:a.set_actor_hidden_in_game(True)
            assert subject
            cap=u.GameplayStatics.get_all_actors_of_class(world,u.SceneCapture2D)[0];cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
            rt=u.RenderingLibrary.create_render_target2d(world,1600,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
            cc.set_editor_property('texture_target',rt);cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
            cc.set_editor_property('capture_every_frame',False);cc.set_editor_property('capture_on_movement',False);cc.set_editor_property('fov_angle',50.)
            pp=cc.get_editor_property('post_process_settings')
            for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-1.).items():pp.set_editor_property(k,v)
            cc.set_editor_property('post_process_settings',pp)
            state=2;stamp=now
        elif state==2:
            label,suffix,alpha=shots[index]
            path='/Game/Enemies/CaveTroll/Animations/Calibrated/A_CT_'+suffix+'_Grip'
            if not u.EditorAssetLibrary.does_asset_exist(path):path='/Game/Enemies/CaveTroll/Animations/A_CT_'+suffix
            anim=u.load_asset(path)
            comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);comp.play_animation(anim,True);comp.set_play_rate(0.);comp.set_position(anim.get_play_length()*alpha,False)
            target=subject.get_actor_location()+u.Vector(0,0,310)
            pos=target+u.Vector(950,1200,300)
            cap.set_actor_location(pos,False,True);cap.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False)
            state=3;stamp=now
        elif state==3:
            hand=comp.get_socket_location('hand_r');head=comp.get_socket_location('head1')
            report['shots'].append({'name':shots[index][0],'time':comp.get_position(),'hand':[hand.x,hand.y,hand.z],'head':[head.x,head.y,head.z]})
            for club in subject.get_components_by_class(u.StaticMeshComponent):
                report['shots'][-1]['club']={'name':club.get_name(),'mesh':str(club.get_editor_property('static_mesh')),'bounds':str(club.get_local_bounds()),'transform':str(club.get_world_transform()),'socket':str(club.get_attach_socket_name())}
            cc.capture_scene();state=4;stamp=now
        elif state==4:
            u.RenderingLibrary.export_render_target(world,rt,str(out),'PIE_'+shots[index][0]+'.png')
            index+=1;stamp=now
            if index<len(shots):state=2
            else:
                assert len({tuple(x['hand']) for x in report['shots']})==len(shots)
                report['status']='passed';finish()
    except Exception:
        report.update(status='failed',error=traceback.format_exc());u.log_error(report['error']);finish()
handle=u.register_slate_post_tick_callback(tick)
