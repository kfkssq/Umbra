"""Fit wrist-local finger landmarks and render a candidate; never saves assets."""
import unreal as u,json,time,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/GripCalibration';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
report={'instances':[],'animations':[],'shots':[]}
def vec(v):return [v.x,v.y,v.z]
def transform(t):return {'location':vec(t.translation),'scale':vec(t.scale3d),'rotation':[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]}
def components(a):
    rows=[]
    for c in a.get_components_by_class(u.SceneComponent):
        if not isinstance(c,(u.StaticMeshComponent,u.SkeletalMeshComponent)):continue
        row={'name':c.get_name(),'socket':str(c.get_attach_socket_name()),'parent':c.get_attach_parent().get_name() if c.get_attach_parent() else None,'relative':transform(c.get_relative_transform()),'collision':str(c.get_collision_enabled())}
        if isinstance(c,u.StaticMeshComponent):row['mesh']=c.static_mesh.get_path_name() if c.static_mesh else None
        else:
            mesh=c.get_skeletal_mesh_asset();row['mesh']=mesh.get_path_name() if mesh else None
            row['animation']=str(c.get_editor_property('animation_data').anim_to_play)
            row['tick_option']=str(c.get_editor_property('visibility_based_anim_tick_option'))
            row['sockets']=[str(s) for s in c.get_all_socket_names() if 'hand' in str(s).lower() or 'weapon' in str(s).lower()]
            if mesh:
                row['socket_api']=[n for n in dir(mesh) if 'socket' in n.lower()]
                socket=mesh.find_socket('hand_r')
                row['hand_r_custom_socket']=None if not socket else {'bone':str(socket.get_editor_property('bone_name')),'location':vec(socket.get_editor_property('relative_location')),'rotation':str(socket.get_editor_property('relative_rotation'))}
            row['hand_landmarks']={b:vec(c.get_socket_location(b)) for b in ['hand_r','index_01_r','index_03_r','middle_01_r','middle_03_r','thumb_03_r']}
        rows.append(row)
    return rows
for path in ['/Game/Maps/L_Prototype','/Game/Enemies/CaveTroll/Review/L_CaveTrollGolemReview']:
    assert L.load_level(path)
    for a in A.get_all_level_actors():
        if a.get_class().get_name()=='BP_CaveTrollGolemPreview_C':report['instances'].append({'map':path,'actor':a.get_actor_label(),'transform':transform(a.get_actor_transform()),'components':components(a)})
for p in E.list_assets('/Game/Enemies/CaveTroll/Animations',True,False):
    if '/Calibrated/' in p:continue
    anim=u.load_asset(p)
    if not isinstance(anim,u.AnimSequence):continue
    source=u.load_asset('/Game/Asset/GiantGolem/AnimSequence/UE4/'+anim.get_name().replace('A_CT_','GiantGolem'))
    roots=[vec(u.AnimationLibrary.get_bone_pose_for_time(anim,'root',anim.get_play_length()*i/8,False).translation) for i in range(9)]
    report['animations'].append({'name':anim.get_name(),'skeleton':anim.get_editor_property('skeleton').get_path_name(),'duration':anim.get_play_length(),'source_duration':source.get_play_length(),'root_motion':anim.get_editor_property('enable_root_motion'),'source_root_motion':source.get_editor_property('enable_root_motion'),'root_span':[max(v[j] for v in roots)-min(v[j] for v in roots) for j in range(3)]})
for a in A.get_all_level_actors():
    if a.get_class().get_name()=='BP_CaveTrollGolemPreview_C':a.set_actor_hidden_in_game(True)
src=A.spawn_actor_from_class(E.load_blueprint_class('/Game/Asset/GiantGolem/Demo/Characters/Mannequins/Meshes/BPGiantGolemNoBeardMann'),u.Vector())
dst=A.spawn_actor_from_class(E.load_blueprint_class('/Game/Enemies/CaveTroll/BP_CaveTrollGolemPreview'),u.Vector())
src.tags=[u.Name('BindingSource')];dst.tags=[u.Name('BindingTarget')]
for a in [src,dst]:a.set_actor_scale3d(u.Vector(2.5,2.5,2.5))
report['source_components']=components(src);report['target_components']=components(dst)
for a in [src,dst]:
    c=a.get_component_by_class(u.SkeletalMeshComponent);c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
capture=A.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,1000));capture.tags=[u.Name('BindingCamera')]
light=A.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-30,yaw=-45));light.get_component_by_class(u.DirectionalLightComponent).set_intensity(8.)
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
shots=[('SourceIdle','source','Idle',.25),('CalibratedIdle','target','Idle',.25),('CalibratedIdleOtherSide','target','Idle',.25),('CalibratedCombo','target','Attack3SwingCombo',.25),('CalibratedSmash','target','AttackSwingSmashDown01',.4),('CalibratedKneel','target','CriticalHitKneelLoop',.25),('CalibratedStomp','target','AttackPowerStomp01',.35),('CalibratedSmashWindup','target','AttackSwingSmashDown01',.25),('CalibratedSmashRecovery','target','AttackSwingSmashDown01',.7)]
def fit_grip(source,target):
    # Similarity fit of actual posed finger landmarks in each wrist's local frame.
    names=['index_01_r','index_02_r','index_03_r','middle_01_r','middle_02_r','middle_03_r','ring_01_r','ring_02_r','ring_03_r','pinky_01_r','pinky_02_r','pinky_03_r','thumb_02_r','thumb_03_r']
    def points(c):
        wrist=c.get_socket_transform('hand_r',u.RelativeTransformSpace.RTS_WORLD)
        return [vec(u.MathLibrary.inverse_transform_location(wrist,c.get_socket_location(n))) for n in names]
    x=points(source);y=points(target);n=len(x)
    cx=[sum(p[i] for p in x)/n for i in range(3)];cy=[sum(p[i] for p in y)/n for i in range(3)]
    xx=[[p[i]-cx[i] for i in range(3)] for p in x];yy=[[p[i]-cy[i] for i in range(3)] for p in y]
    S=[[sum(a[i]*b[j] for a,b in zip(xx,yy)) for j in range(3)] for i in range(3)]
    a,b,c=S[0];d,e,f=S[1];g,h,i=S[2]
    N=[[a+e+i,f-h,g-c,b-d],[f-h,a-e-i,b+d,c+g],[g-c,b+d,-a+e-i,f+h],[b-d,c+g,f+h,-a-e+i]]
    shift=max(sum(abs(v) for v in row) for row in N)+1
    q=[1.,0.,0.,0.]
    for _ in range(200):
        v=[sum(N[j][k]*q[k] for k in range(4))+shift*q[j] for j in range(4)];norm=math.sqrt(sum(t*t for t in v));q=[t/norm for t in v]
    rot=u.Quat(q[1],q[2],q[3],q[0]);inv=u.Quat(-rot.x,-rot.y,-rot.z,rot.w)
    def rotate(p):
        v=rot*u.Quat(p[0],p[1],p[2],0)*inv;return [v.x,v.y,v.z]
    rx=[rotate(p) for p in xx]
    scale=sum(sum(a[j]*b[j] for j in range(3)) for a,b in zip(rx,yy))/sum(sum(t*t for t in p) for p in xx)
    rc=rotate(cx);translation=[cy[j]-scale*rc[j] for j in range(3)]
    errors=[math.sqrt(sum((scale*rotate(a)[j]+translation[j]-b[j])**2 for j in range(3))) for a,b in zip(x,y)]
    r=u.MathLibrary.quat_rotator(rot)
    report['fit']={'names':names,'source_points':x,'target_points':y,'scale':scale,'location':translation,'rotation':{'pitch':r.pitch,'yaw':r.yaw,'roll':r.roll},'landmark_rms_cm':math.sqrt(sum(t*t for t in errors)/n)}
    assert .5<scale<5
    return u.Transform(location=u.Vector(*translation),rotation=r,scale=u.Vector(scale,scale,scale))
state=0;index=0;stamp=time.monotonic();start=stamp;busy=False;done=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    global done
    done=True;report.update(status='failed' if error else 'passed',error=error)
    (out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    u.unregister_slate_post_tick_callback(handle)
    L.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global state,index,stamp,busy,world,s,d,cap,cc,rt,subject,comp,club,original
    if busy or done:return
    busy=True
    try:
        now=time.monotonic();assert now-start<180
        if now-stamp<1.5:return
        if state==0:L.editor_request_begin_play();state=1;stamp=now;return
        if state==1:
            world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
            if not world:return
            s=u.GameplayStatics.get_all_actors_with_tag(world,'BindingSource')[0];d=u.GameplayStatics.get_all_actors_with_tag(world,'BindingTarget')[0]
            cap=u.GameplayStatics.get_all_actors_with_tag(world,'BindingCamera')[0];cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
            rt=u.RenderingLibrary.create_render_target2d(world,1400,1000,u.TextureRenderTargetFormat.RTF_RGBA8)
            cc.set_editor_properties(dict(texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,capture_every_frame=False,capture_on_movement=False,fov_angle=45.))
            pp=cc.get_editor_property('post_process_settings')
            for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-1.).items():pp.set_editor_property(k,v)
            cc.set_editor_property('post_process_settings',pp)
            club=d.get_component_by_class(u.StaticMeshComponent)
            for a,path in [(s,'/Game/Asset/GiantGolem/AnimSequence/UE5/GiantGolemIdle'),(d,'/Game/Enemies/CaveTroll/Animations/A_CT_Idle')]:
                c=a.get_component_by_class(u.SkeletalMeshComponent);anim=u.load_asset(path);c.play_animation(anim,True);c.set_play_rate(0.);c.set_position(anim.get_play_length()*.25,False)
            state=5;stamp=now
        elif state==5:
            original=fit_grip(s.get_component_by_class(u.SkeletalMeshComponent),d.get_component_by_class(u.SkeletalMeshComponent))
            (out/'candidate.json').write_text(json.dumps(report['fit'],indent=2),encoding='utf8')
            state=2;stamp=now
        elif state==2:
            label,kind,suffix,alpha=shots[index];subject=s if kind=='source' else d
            s.set_actor_hidden_in_game(subject!=s);d.set_actor_hidden_in_game(subject!=d)
            comp=subject.get_component_by_class(u.SkeletalMeshComponent)
            d.get_component_by_class(u.SkeletalMeshComponent).set_visibility(kind!='weapon',False)
            club.set_relative_transform(original,False,True)
            if kind=='zero':club.set_relative_transform(u.Transform(location=u.Vector(),rotation=u.Rotator(),scale=u.Vector(1,1,1)),False,True)
            path='/Game/Asset/GiantGolem/AnimSequence/UE5/GiantGolem'+suffix if kind=='source' else '/Game/Enemies/CaveTroll/Animations/A_CT_'+suffix
            if kind!='source' and suffix in ['AttackSwingSmashDown01','CriticalHitKneelLoop']:path='/Game/Enemies/CaveTroll/Animations/Calibrated/A_CT_'+suffix+'_Grip'
            anim=u.load_asset(path);comp.play_animation(anim,True);comp.set_play_rate(0.);comp.set_position(anim.get_play_length()*alpha,False)
            state=3;stamp=now
        elif state==3:
            hand=comp.get_socket_location('hand_r');target=hand if index<3 else u.Vector(0,0,250)
            pos=target+(u.Vector(-450,550,180) if index==2 else u.Vector(450,550,180)) if index<3 else target+u.Vector(1250,1400,450)
            cap.set_actor_location(pos,False,True);cap.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False)
            report['shots'].append({'name':shots[index][0],'hand':vec(hand),'components':components(subject)})
            cc.capture_scene();state=4;stamp=now
        else:
            u.RenderingLibrary.export_render_target(world,rt,str(out),shots[index][0]+'.png')
            index+=1;stamp=now
            if index==len(shots):finish()
            else:state=2
    except Exception:finish(traceback.format_exc())
    finally:busy=False
handle=u.register_slate_post_tick_callback(tick)


