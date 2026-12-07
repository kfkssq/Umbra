"""Isolated review copies of existing Greystone stun, retargeted to current enemies. No BP saves."""
import unreal as u, json
from pathlib import Path
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools()
root='/Game/Combat/Elements/Review/Stun'
out=Path(u.Paths.project_saved_dir())/'ElementalStatusRevision';out.mkdir(exist_ok=True)
def load(p):
    a=u.load_asset(p);assert a,p
    return a
def save(a): assert E.save_loaded_asset(a,False)
def create(name,cls,factory):
    p=root+'/'+name
    return load(p) if E.does_asset_exist(p) else T.create_asset(name,root,cls,factory)
source=load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone')
original=load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Stun_Idle')
srcpath=root+'/A_Source_StunReview'
clip=load(srcpath) if E.does_asset_exist(srcpath) else E.duplicate_asset(original.get_path_name(),srcpath)
original_additive=str(original.get_editor_property('additive_anim_type'))
clip.set_editor_property('additive_anim_type',u.AdditiveAnimationType.AAT_NONE);save(clip)
src=create('IK_GreystoneStunReview',u.IKRigDefinition,u.IKRigDefinitionFactory())
c=u.IKRigController.get_controller(src);assert c.set_skeletal_mesh(source);assert c.set_retarget_root('pelvis')
chains=[('Root','root','root'),('Spine','spine_01','spine_03'),('Head','neck_01','head')]
for s in ['l','r']:
    chains += [('Clavicle_'+s,'clavicle_'+s,'clavicle_'+s),('Arm_'+s,'upperarm_'+s,'hand_'+s),('Leg_'+s,'thigh_'+s,'foot_'+s),('Toe_'+s,'ball_'+s,'ball_'+s)]
    chains += [(f+'_'+s,f+'_01_'+s,f+'_03_'+s) for f in ['thumb','index','middle','ring','pinky']]
if not c.get_retarget_chains():
    for name,start,end in chains: c.add_retarget_chain(name,start,end,'None')
save(src)
report={'source':original.get_path_name(),'original_additive':original_additive,'clips':[]}
for name,meshpath,rigpath in [
    ('Knight','/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full_With_Sword','/Game/Enemies/DarkKnight/Retarget/IK_DarkKnightRecovery'),
    ('Skeleton','/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight','/Game/Enemies/Skeleton/Retarget/IK_Skeleton')]:
    mesh=load(meshpath);dst=load(rigpath)
    rt=create('RTG_Greystone_'+name+'_Review',u.IKRetargeter,u.IKRetargetFactory());ctl=u.IKRetargeterController.get_controller(rt)
    ctl.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src);ctl.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst)
    ctl.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,source);ctl.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,mesh)
    ctl.add_default_ops();ctl.auto_map_chains(u.AutoMapChainType.EXACT,True)
    ctl.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN);save(rt)
    p=root+'/A_'+name+'_StunReview'
    if not E.does_asset_exist(p):
        args=u.IKRetargetBatchOperationInputs();args.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data(srcpath)],source_mesh=source,target_mesh=mesh,ik_retarget_asset=rt,search='A_Source_',replace='A_'+name+'_',target_path=root,use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
        result=u.IKRetargetBatchOperation.run_batch_retarget(args);assert len(result)==1;save(result[0].get_asset())
    result=load(p);assert result.get_editor_property('skeleton')==mesh.get_editor_property('skeleton');save(result)
    report['clips'].append({'path':p,'duration':result.get_play_length(),'skeleton':str(result.get_editor_property('skeleton'))})
vfx=load('/Game/Asset/BuffLoop/NS/Vfx_DizzyBlind');assert isinstance(vfx,u.NiagaraSystem)
report['vfx']=vfx.get_path_name()
(out/'stun_assets.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('STATUS_STUN_REVIEW_ASSETS_OK')
