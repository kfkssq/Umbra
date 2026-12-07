"""Reload final assets, render representative poses, and PIE-test presentation playback."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
root='/Game/Enemies/CaveTroll'
report={'renders':[],'pie_samples':[]}
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
dependencies=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
report['import_counts']={};missing={};redirectors=[]
for folder in ['/Game/Asset/GiantGolem','/Game/Asset/TrollCollection',root]:
    data=registry.get_assets_by_path(folder,recursive=True);report['import_counts'][folder]=len(data)
    for item in data:
        package=str(item.package_name)
        if str(item.asset_class_path.asset_name)=='ObjectRedirector':redirectors.append(package)
        absent=[]
        for dep in registry.get_dependencies(package,dependencies):
            path=str(dep)
            if path.startswith('/Game/') and not any((Path(u.Paths.project_content_dir())/(path[6:]+ext)).exists() for ext in ['.uasset','.umap']):absent.append(path)
        if absent:missing[package]=absent
report['missing_dependencies']=missing;report['redirectors']=redirectors
(out/'import_readback.json').write_text(json.dumps(report,indent=2),encoding='utf8')
assert not missing,str(missing)
assert not redirectors,str(redirectors)
assert level.load_level(root+'/Review/L_CaveTrollGolemReview')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
subjects={a.get_actor_label():a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Review_')}
report['subjects']=list(subjects)
capture=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(3500,3400,2300),transient=True)
cc=capture.get_component_by_class(u.SceneCaptureComponent2D)
cc.set_mobility(u.ComponentMobility.MOVABLE)
cc.set_editor_property('capture_every_frame',False)
cc.set_editor_property('capture_on_movement',False)
for a in actors.get_all_level_actors():
    light=a.get_component_by_class(u.SkyLightComponent)
    if light:
        light.set_mobility(u.ComponentMobility.MOVABLE);light.set_intensity(3.);light.recapture_sky()
key=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-30,yaw=-140),transient=True)
key.get_component_by_class(u.DirectionalLightComponent).set_intensity(12.)
rt=u.RenderingLibrary.create_render_target2d(world,1600,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
cc.set_editor_property('texture_target',rt);cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cc.set_editor_property('fov_angle',50.)
pp=cc.get_editor_property('post_process_settings')
for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_bloom_intensity=True,bloom_intensity=0.).items():pp.set_editor_property(k,v)
cc.set_editor_property('post_process_settings',pp)
shots=[('Idle','Idle',.25),('Combo','Attack3SwingCombo',.4),('Smash','AttackSwingSmashDown01',.65),('Stomp','AttackPowerStomp01',.5),('Kneel','CriticalHitKneelLoop',.25),('Walk','MoveWalkForward',.35)]
index=0;phase='prepare';stamp=time.monotonic();pie_started=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish():
    (out/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global phase,index,stamp,pie_started
    try:
        now=time.monotonic()
        if now-stamp < (15 if index==0 and phase=='prepare' else 3):return
        if phase=='prepare':
            label,suffix,alpha=shots[index];a=subjects['Review_'+label]
            path=root+'/Animations/Calibrated/A_CT_'+suffix+'_Grip'
            anim=u.load_asset(path if E.does_asset_exist(path) else root+'/Animations/A_CT_'+suffix)
            comp=a.get_component_by_class(u.SkeletalMeshComponent)
            comp.set_update_animation_in_editor(True)
            comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
            comp.set_animation(anim);comp.stop();comp.set_position(alpha*anim.get_play_length(),False)
            origin,extent=a.get_actor_bounds(False)
            height=max(500.,extent.z*2)
            target=a.get_actor_location()+u.Vector(0,0,height*.48)
            pos=target+u.Vector(-height*1.45,height*1.6,height*.35)
            capture.set_actor_location(pos,False,True);capture.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False)
            report.setdefault('framing',[]).append({'label':label,'origin':str(origin),'extent':str(extent),'camera':str(capture.get_actor_location()),'height':height})
            phase='capture';stamp=now
        elif phase=='capture':
            label=shots[index][0];cc.capture_scene()
            phase='export';stamp=now
        elif phase=='export':
            label=shots[index][0]
            u.RenderingLibrary.export_render_target(world,rt,str(out),label+'.png')
            report['renders'].append(label+'.png');index+=1;stamp=now
            if index<len(shots):phase='prepare'
            else:
                actors.destroy_actor(capture)
                # Reload to restore authored looping playback before entering PIE.
                assert level.load_level(root+'/Review/L_CaveTrollGolemReview')
                u.EditorLevelLibrary.editor_play_simulate();phase='pie';pie_started=now
        elif phase=='pie':
            game=u.EditorLevelLibrary.get_game_world()
            if not game:
                assert now-pie_started<30,'PIE world unavailable';return
            rows=[]
            for a in u.GameplayStatics.get_all_actors_of_class(game,u.Actor):
                c=a.get_component_by_class(u.SkeletalMeshComponent)
                if c and c.get_skeletal_mesh_asset() and 'SK_Cave_troll' in c.get_skeletal_mesh_asset().get_path_name():
                    hand=c.get_socket_location('hand_r');head=c.get_socket_location('head1')
                    rows.append({'name':a.get_name(),'hand':[hand.x,hand.y,hand.z],'head':[head.x,head.y,head.z],'animation_mode':str(c.get_animation_mode())})
            assert len(rows)==6,len(rows)
            report['pie_samples'].append(rows);stamp=now
            if len(report['pie_samples'])>=3:
                assert report['pie_samples'][0]!=report['pie_samples'][-1],'Animation poses did not advance'
                u.EditorLevelLibrary.editor_end_play();phase='finish'
        elif phase=='finish':
            report['status']='passed';finish()
    except Exception:
        report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
        try:u.EditorLevelLibrary.editor_end_play()
        except Exception:pass
        finish()
handle=u.register_slate_post_tick_callback(tick)

