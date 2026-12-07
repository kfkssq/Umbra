"""Bake Giant Golem UE4 clips onto Cave Troll. Vendor assets remain unchanged."""
import json, traceback, math
from pathlib import Path
import unreal as u

P=Path(u.Paths.project_dir()).resolve()
out=P.parent if P.name=='Stage' else P/'Saved/TrollGolemImport'
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools()
root='/Game/Enemies/CaveTroll'
report={'assets':[]}
def load(p):
    a=u.load_asset(p);assert a,p;return a
def save(a):assert E.save_loaded_asset(a,False)
def asset(name,folder,cls,factory):
    path=root+'/'+folder+'/'+name
    return load(path) if E.does_asset_exist(path) else T.create_asset(name,root+'/'+folder,cls,factory)
def rig(name,mesh):
    a=asset(name,'Retarget',u.IKRigDefinition,u.IKRigDefinitionFactory())
    c=u.IKRigController.get_controller(a)
    assert c.set_skeletal_mesh(mesh);assert c.set_retarget_root('pelvis')
    probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(mesh)
    bones={str(probe.get_bone_name(i)) for i in range(probe.get_num_bones())}
    report[name]={'bones':sorted(bones),'mesh':mesh.get_path_name()}
    if not c.get_retarget_chains():
        chains=[('Root','root','root'),('Spine','spine_01','spine_03'),('Head','neck_01','head' if 'head' in bones else 'head1')]
        for s in ['l','r']:
            chains += [('Clavicle_'+s,'clavicle_'+s,'clavicle_'+s),('Arm_'+s,'upperarm_'+s,'hand_'+s),('Leg_'+s,'thigh_'+s,'foot_'+s),('Toe_'+s,'ball_'+s,'ball_'+s)]
            chains += [(f+'_'+s,f+'_01_'+s,f+'_03_'+s) for f in ['thumb','index','middle','ring','pinky']]
        for name,start,end in chains:
            assert start in bones and end in bones,(name,start,end)
            assert str(c.add_retarget_chain(name,start,end,'None'))==name
    save(a);return a
try:
    srcmesh=load('/Game/Asset/GiantGolem/Demo/Characters/MannequinUE4/Meshes/SKMannequin')
    dstmesh=load('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll')
    report['target_bounds']=str(dstmesh.get_bounds())
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    bp=load('/Game/Asset/GiantGolem/Demo/Characters/Mannequins/Meshes/BPGiantGolemMann')
    actor=actors.spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,-20000),transient=True)
    report['vendor_components']=[{'name':x.get_name(),'class':x.get_class().get_name(),'socket':str(x.get_attach_socket_name()),'transform':str(x.get_relative_transform()),'mesh':str(x.get_editor_property('static_mesh')) if isinstance(x,u.StaticMeshComponent) else ''} for x in actor.get_components_by_class(u.SceneComponent)]
    actors.destroy_actor(actor)
    src=rig('IK_GolemUE4',srcmesh);dst=rig('IK_CaveTroll',dstmesh)
    rt=asset('RTG_Golem_CaveTroll','Retarget',u.IKRetargeter,u.IKRetargetFactory())
    c=u.IKRetargeterController.get_controller(rt)
    c.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src);c.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst)
    c.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,srcmesh);c.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,dstmesh)
    if c.get_num_retarget_ops()==0:c.add_default_ops()
    c.auto_map_chains(u.AutoMapChainType.EXACT,True)
    c.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
    save(rt)
    paths=E.list_assets('/Game/Asset/GiantGolem/AnimSequence/UE4',recursive=True,include_folder=False)
    clips=[load(p) for p in paths]
    clips=[a for a in clips if isinstance(a,u.AnimSequence)]
    report['source_count']=len(clips)
    pending=[a for a in clips if not E.does_asset_exist(root+'/Animations/'+a.get_name().replace('GiantGolem','A_CT_'))]
    if pending:
        args=u.IKRetargetBatchOperationInputs()
        args.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data(a.get_path_name()) for a in pending],source_mesh=srcmesh,target_mesh=dstmesh,ik_retarget_asset=rt,search='GiantGolem',replace='A_CT_',target_path=root+'/Animations',use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
        results=u.IKRetargetBatchOperation.run_batch_retarget(args)
        assert len(results)==len(pending),(len(results),len(pending))
    for source in clips:
        a=load(root+'/Animations/'+source.get_name().replace('GiantGolem','A_CT_'))
        assert a.get_editor_property('skeleton')==dstmesh.skeleton
        assert abs(a.get_play_length()-source.get_play_length())<.001
        save(a)
        samples=[]
        for alpha in [0.,.25,.5,.75,1.]:
            p=u.AnimationLibrary.get_bone_pose_for_time(a,'pelvis',a.get_play_length()*alpha,False)
            xyz=[p.translation.x,p.translation.y,p.translation.z]
            assert all(math.isfinite(v) for v in xyz)
            samples.append(xyz)
        report['assets'].append({'path':a.get_path_name(),'source':source.get_path_name(),'duration':a.get_play_length(),'root_motion':a.get_editor_property('enable_root_motion'),'pelvis_samples':samples})
    report['status']='passed'
except Exception:
    report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'retarget.json').write_text(json.dumps(report,indent=2),encoding='utf8')
