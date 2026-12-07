"""Create project copies and retarget absolute source poses; vendor files are never saved."""
import unreal as u
import json
from pathlib import Path
root='/Game/Enemies/DarkKnight'
tools=u.AssetToolsHelpers.get_asset_tools()
source=u.load_asset('/Game/Asset/UltimateHitReactionSystem/Demo/Mannequins/Meshes/SKM_Manny')
target=u.load_asset('/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full_With_Sword')
assert source and target
created=[]
def create(name,cls,factory):
    path=root+'/Retarget/'+name
    if u.EditorAssetLibrary.does_asset_exist(path):return u.load_asset(path)
    a=tools.create_asset(name,root+'/Retarget',cls,factory);assert a
    created.append(a);return a
src_rig=create('IK_MannyRecovery',u.IKRigDefinition,u.IKRigDefinitionFactory())
dst_rig=create('IK_DarkKnightRecovery',u.IKRigDefinition,u.IKRigDefinitionFactory())
chains=[('Root','root','root'),('Spine','spine_01','spine_05'),('Head','neck_01','head')]
for s in ['l','r']:
    chains += [('Clavicle_'+s,'clavicle_'+s,'clavicle_'+s),('Arm_'+s,'upperarm_'+s,'hand_'+s),
        ('Leg_'+s,'thigh_'+s,'foot_'+s),('Toe_'+s,'ball_'+s,'ball_'+s)]
    chains += [(f+'_'+s,f+'_01_'+s,f+'_03_'+s) for f in ['thumb','index','middle','ring','pinky']]
for rig,mesh in [(src_rig,source),(dst_rig,target)]:
    if rig not in created:continue
    c=u.IKRigController.get_controller(rig)
    assert c.set_skeletal_mesh(mesh);assert c.set_retarget_root('pelvis')
    for name,start,end in chains:assert str(c.add_retarget_chain(name,start,end,'None'))==name
rt=create('RTG_Manny_DarkKnight',u.IKRetargeter,u.IKRetargetFactory())
c=u.IKRetargeterController.get_controller(rt)
if rt in created:
    c.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src_rig);c.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst_rig)
    c.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,source);c.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,target)
    c.add_default_ops();c.auto_map_chains(u.AutoMapChainType.EXACT,True)
    c.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
for a in created:assert u.EditorAssetLibrary.save_loaded_asset(a,False)
report=[]
for suffix,name in [('Explosion/AS_HitReaction_Explosion_Front','ExplosionFront'),('Heavy/Front/AS_HitReaction_Heavy_Front_Chest','HeavyFront')]:
    dest=root+'/Retarget/A_DK_'+name
    if u.EditorAssetLibrary.does_asset_exist(dest):continue
    copy_path=root+'/Retarget/A_Source_'+name
    copy=u.load_asset(copy_path) if u.EditorAssetLibrary.does_asset_exist(copy_path) else u.EditorAssetLibrary.duplicate_asset(
        '/Game/Asset/UltimateHitReactionSystem/Animations/HitReaction/'+suffix,copy_path)
    assert copy
    copy.set_editor_property('additive_anim_type',u.AdditiveAnimationType.AAT_NONE)
    assert u.EditorAssetLibrary.save_loaded_asset(copy,False)
    inputs=u.IKRetargetBatchOperationInputs()
    inputs.set_editor_properties(dict(assets_to_retarget=[u.EditorAssetLibrary.find_asset_data(copy_path)],
        source_mesh=source,target_mesh=target,ik_retarget_asset=rt,search='A_Source_',replace='A_DK_',
        target_path=root+'/Retarget',use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
    results=u.IKRetargetBatchOperation.run_batch_retarget(inputs);assert len(results)==1
    a=results[0].get_asset();assert a.get_editor_property('skeleton')==target.skeleton
    assert u.EditorAssetLibrary.save_loaded_asset(a,False)
    report.append({'path':a.get_path_name(),'duration':a.get_play_length()})
out=Path(u.Paths.project_saved_dir())/'DarkKnightRecovery';out.mkdir(exist_ok=True)
(out/'retarget.json').write_text(json.dumps(report,indent=2))
u.log('DARK_KNIGHT_RETARGET_COMPLETE')
