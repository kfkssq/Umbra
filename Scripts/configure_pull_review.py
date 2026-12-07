"""Create review-only directional gaits. Never saves production enemies or skills."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;L=u.UmbraEnemyRecoveryEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview';out.mkdir(exist_ok=True)
directions=['Bwd','BwdLeft','Left','FwdLeft','Fwd','FwdRight','Right','BwdRight','Bwd']
source='/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Walk_Alert_'
knight=[u.load_asset(source+d) for d in directions];assert all(knight)
root='/Game/Enemies/Skeleton/Review/Pull'
rt=u.load_asset('/Game/Enemies/Skeleton/Retarget/RTG_Knight_Skeleton');assert rt
src=u.load_asset('/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full')
dst=u.load_asset('/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight')
for direction in dict.fromkeys(directions):
    path=root+'/A_SK_Pull_'+direction
    if E.does_asset_exist(path):continue
    args=u.IKRetargetBatchOperationInputs()
    args.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data(source+direction)],source_mesh=src,target_mesh=dst,
        ik_retarget_asset=rt,search='Anim_DKM_Walk_Alert_',replace='A_SK_Pull_',target_path=root,
        use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
    result=u.IKRetargetBatchOperation.run_batch_retarget(args);assert len(result)==1
    a=result[0].get_asset();assert a.get_editor_property('skeleton')==dst.skeleton
    assert E.save_loaded_asset(a,False)
skeleton=[u.load_asset(root+'/A_SK_Pull_'+d) for d in directions];assert all(skeleton)
report={'assets':[]}
for kind,clips in [('DarkKnight',knight),('Skeleton',skeleton)]:
    folder='/Game/Enemies/'+kind+'/Review/Pull';bp_path=folder+'/ABP_PullReview';space_path=folder+'/BS_PullDirections'
    space=u.load_asset(space_path) if E.does_asset_exist(space_path) else L.create_pull_review_blend_space(clips,space_path)
    assert space,space_path
    bp=u.load_asset(bp_path) if E.does_asset_exist(bp_path) else E.duplicate_asset('/Game/Enemies/'+kind+'/Animation/ABP_'+kind,bp_path)
    assert bp and L.configure_pull_review_graph(bp,space),bp_path
    report['assets'].append(dict(kind=kind,bp=bp.get_path_name(),blendspace=space.get_path_name(),clips=[a.get_path_name() for a in clips]))
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('PULL_REVIEW_ASSETS_OK')
