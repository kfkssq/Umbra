"""Retarget the existing approved generic evade to Sparrow, using UE IK tools only."""
import unreal as u
E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
root='/Game/Characters/Rogue/Animation'
created=[]
def load(p):
    a=u.load_asset(p);assert a,p;return a
def create(n,c,f):
    p=root+'/'+n
    if E.does_asset_exist(p):return load(p)
    a=T.create_asset(n,root,c,f);assert a;created.append(a);return a
source=load('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
target=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow')
src=create('IK_EvadeManny',u.IKRigDefinition,u.IKRigDefinitionFactory())
dst=create('IK_EvadeSparrow',u.IKRigDefinition,u.IKRigDefinitionFactory())
for rig,mesh,spine in [(src,source,'spine_05'),(dst,target,'spine_03')]:
    if rig not in created:continue
    c=u.IKRigController.get_controller(rig)
    assert c.set_skeletal_mesh(mesh);assert c.set_retarget_root('pelvis')
    chains=[('Root','root','root'),('Spine','spine_01',spine),('Head','neck_01','head')]
    for side in ['l','r']:
        chains.extend([('Clavicle_'+side,'clavicle_'+side,'clavicle_'+side),('Arm_'+side,'upperarm_'+side,'hand_'+side),('Leg_'+side,'thigh_'+side,'foot_'+side),('Toe_'+side,'ball_'+side,'ball_'+side)])
    for name,start,end in chains:assert str(c.add_retarget_chain(name,start,end,'None'))==name
    assert E.save_loaded_asset(rig,False)
rt=create('RTG_EvadeSparrow',u.IKRetargeter,u.IKRetargetFactory())
if rt in created:
    c=u.IKRetargeterController.get_controller(rt)
    c.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src);c.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst)
    c.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,source);c.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,target)
    c.add_default_ops();c.auto_map_chains(u.AutoMapChainType.EXACT,True)
    c.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
    assert E.save_loaded_asset(rt,False)
path=root+'/AS_SparrowEvade'
if not E.does_asset_exist(path):
    inputs=u.IKRetargetBatchOperationInputs()
    inputs.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data('/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash')],source_mesh=source,target_mesh=target,ik_retarget_asset=rt,search='MM_Dash',replace='AS_SparrowEvade',target_path=root,use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
    assert len(u.IKRetargetBatchOperation.run_batch_retarget(inputs))==1
anim=load(path);anim.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));assert E.save_loaded_asset(anim,False)
factory=u.AnimMontageFactory();factory.set_editor_properties(dict(source_animation=anim,target_skeleton=anim.get_editor_property('skeleton')))
am=create('AM_SparrowEvade',u.AnimMontage,factory)
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(am,anim,1)
assert E.save_loaded_asset(am,False)
bp=load('/Game/Characters/Rogue/BP_SparrowPlayerState')
u.get_default_object(bp.generated_class()).survival_component.set_editor_property('dash_montage',am)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
u.log('SPARROW_EVADE_CONFIGURED')
