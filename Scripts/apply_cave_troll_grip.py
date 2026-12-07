"""Apply reviewed grip configuration to the preview BP and its map instances."""
import unreal as u,json,shutil
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/GripCalibration'
cfg=json.loads((P/'Scripts/CaveTrollGrip.json').read_text(encoding='utf8'))
contact=json.loads((out/'contact_authoring.json').read_text(encoding='utf8'))
assert contact['status']=='passed' and all(x['after_bounds_min_240fps_cm']>=0 for x in contact['clips']),contact
E=u.EditorAssetLibrary;root='/Game/Enemies/CaveTroll';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not L.is_in_play_in_editor()
backup=out/'BeforeApply';backup.mkdir(exist_ok=True)
for rel in ['Enemies/CaveTroll/BP_CaveTrollGolemPreview.uasset','Enemies/CaveTroll/Review/L_CaveTrollGolemReview.umap','Maps/L_Prototype.umap']:
    dst=backup/Path(rel).name
    if not dst.exists():shutil.copy2(P/'Content'/rel,dst)
def apply(c,instance=True):
    # SCS owns the template's attachment; validate the constructed component instead.
    if instance:assert str(c.get_attach_socket_name())=='hand_r'
    c.set_editor_property('relative_location',u.Vector(*cfg['location']))
    c.set_editor_property('relative_rotation',u.Rotator(**cfg['rotation']))
    c.set_editor_property('relative_scale3d',u.Vector(cfg['scale'],cfg['scale'],cfg['scale']))
def transform(a):
    p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();return [p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z]
bp=u.load_asset(root+'/BP_CaveTrollGolemPreview');sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);lib=u.SubobjectDataBlueprintFunctionLibrary
seen=[];changed=0
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    obj=lib.get_object_for_blueprint(lib.get_data(h),bp)
    if not obj or obj in seen:continue
    seen.append(obj)
    if isinstance(obj,u.StaticMeshComponent) and obj.get_name().startswith('Club'):apply(obj,False);changed+=1
assert changed==1
u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
report={'config':cfg,'instances':[]}
for path in [root+'/Review/L_CaveTrollGolemReview','/Game/Maps/L_Prototype']:
    assert L.load_level(path)
    before={a.get_path_name():transform(a) for a in A.get_all_level_actors()}
    for a in A.get_all_level_actors():
        if a.get_class()!=bp.generated_class():continue
        clubs=[c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Club'];assert len(clubs)==1;apply(clubs[0])
        c=a.get_component_by_class(u.SkeletalMeshComponent);anim=c.get_editor_property('animation_data').anim_to_play
        for suffix in ['AttackSwingSmashDown01','CriticalHitKneelLoop']:
            if anim and anim.get_name() in ['A_CT_'+suffix,'A_CT_'+suffix+'_Grip']:
                c.override_animation_data(u.load_asset(root+'/Animations/Calibrated/A_CT_'+suffix+'_Grip'),True,True,0.,1.)
        report['instances'].append({'map':path,'label':a.get_actor_label(),'animation':str(c.get_editor_property('animation_data').anim_to_play)})
    assert before=={a.get_path_name():transform(a) for a in A.get_all_level_actors()}
    assert L.save_current_level()
report.update(status='passed',actor_transforms_unchanged=True)
(out/'applied.json').write_text(json.dumps(report,indent=2),encoding='utf8')
