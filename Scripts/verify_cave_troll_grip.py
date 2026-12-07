"""Read back saved grip and verify non-arm animation tracks retain their source poses."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/GripCalibration'
cfg=json.loads((P/'Scripts/CaveTrollGrip.json').read_text(encoding='utf8'))
expected=u.Transform(location=u.Vector(*cfg['location']),rotation=u.Rotator(**cfg['rotation']),scale=u.Vector(cfg['scale'],cfg['scale'],cfg['scale']))
root='/Game/Enemies/CaveTroll';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
report={'instances':[],'clips':[]}
for path in [root+'/Review/L_CaveTrollGolemReview','/Game/Maps/L_Prototype']:
    assert L.load_level(path)
    for a in A.get_all_level_actors():
        if a.get_class().get_name()!='BP_CaveTrollGolemPreview_C':continue
        c=next(x for x in a.get_components_by_class(u.StaticMeshComponent) if x.get_name()=='Club')
        t=c.get_relative_transform();assert (t.translation-expected.translation).length()<.001
        assert (t.scale3d-expected.scale3d).length()<.001
        assert abs(sum(getattr(t.rotation,k)*getattr(expected.rotation,k) for k in ['x','y','z','w']))>.99999
        assert str(c.get_attach_socket_name())=='hand_r'
        report['instances'].append(a.get_actor_label())
assert len(report['instances'])==7
probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
bones=[str(probe.get_bone_name(i)) for i in range(probe.get_num_bones()) if str(probe.get_bone_name(i)) not in ['upperarm_r','lowerarm_r','hand_r']]
for suffix in ['AttackSwingSmashDown01','CriticalHitKneelLoop']:
    original=u.load_asset(root+'/Animations/A_CT_'+suffix);corrected=u.load_asset(root+'/Animations/Calibrated/A_CT_'+suffix+'_Grip')
    assert abs(original.get_play_length()-corrected.get_play_length())<.0001
    maxpos=0.;minrot=1.
    for b in bones:
        for i in range(9):
            t=original.get_play_length()*i/8
            a=u.AnimationLibrary.get_bone_pose_for_time(original,b,t,False);v=u.AnimationLibrary.get_bone_pose_for_time(corrected,b,t,False)
            maxpos=max(maxpos,(a.translation-v.translation).length())
            minrot=min(minrot,abs(sum(getattr(a.rotation,k)*getattr(v.rotation,k) for k in ['x','y','z','w'])))
    assert maxpos<.01 and minrot>.9999,(suffix,maxpos,minrot)
    report['clips'].append({'name':suffix,'duration':corrected.get_play_length(),'other_bones':len(bones),'max_position_difference_cm':maxpos,'min_rotation_dot':minrot})
report['status']='passed'
(out/'saved_verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
