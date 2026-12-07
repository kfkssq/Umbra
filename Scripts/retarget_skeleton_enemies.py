"""Project-only skeleton recovery and sword-attack derivatives. Never saves vendor assets."""
import unreal as u
import json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'KnightSkeleton';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
root='/Game/Enemies/Skeleton';report={'assets':[]}
def load(p):
    a=u.load_asset(p);assert a,p;return a
def save(a):assert E.save_loaded_asset(a,False)
def create(n,cls,f):
    p=root+'/Retarget/'+n
    return load(p) if E.does_asset_exist(p) else T.create_asset(n,root+'/Retarget',cls,f)
def rig(n,mesh,spine):
    a=create(n,u.IKRigDefinition,u.IKRigDefinitionFactory());c=u.IKRigController.get_controller(a)
    assert c.set_skeletal_mesh(mesh);assert c.set_retarget_root('pelvis')
    if not c.get_retarget_chains():
        chains=[('Root','root','root'),('Spine','spine_01',spine),('Head','neck_01','head')]
        for s in ['l','r']:
            chains += [('Clavicle_'+s,'clavicle_'+s,'clavicle_'+s),('Arm_'+s,'upperarm_'+s,'hand_'+s),('Leg_'+s,'thigh_'+s,'foot_'+s),('Toe_'+s,'ball_'+s,'ball_'+s)]
            chains += [(f+'_'+s,f+'_01_'+s,f+'_03_'+s) for f in ['thumb','index','middle','ring','pinky']]
        for name,start,end in chains:assert str(c.add_retarget_chain(name,start,end,'None'))==name
    save(a);return a
def run():
    target=load('/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight')
    report['mesh_materials']=[{'slot':str(m.material_slot_name),'material':m.material_interface.get_path_name() if m.material_interface else None} for m in target.materials]
    report['vendor_anims']=[]
    for p in E.list_assets('/Game/Asset/Undead_Knight/Animation'):
        a=load(p)
        if isinstance(a,u.AnimSequence):report['vendor_anims'].append({'path':p,'length':a.get_play_length(),'skeleton':a.get_editor_property('skeleton').get_path_name()})
    level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    for name in ['SK_Undead_Knight_Blueprint','SK_Undead_Knight_Cloth_Blueprint']:
        b=load('/Game/Asset/Undead_Knight/Blueprint/'+name)
        a=actors.spawn_actor_from_class(b.generated_class(),u.Vector(0,0,-20000),transient=True)
        report[name]=[{'name':c.get_name(),'type':c.get_class().get_name(),'transform':str(c.get_relative_transform()),'mesh':str(c.get_skeletal_mesh_asset()) if isinstance(c,u.SkeletalMeshComponent) else str(c.get_editor_property('static_mesh')) if isinstance(c,u.StaticMeshComponent) else '', 'visible':c.is_visible()} for c in a.get_components_by_class(u.SceneComponent)]
        actors.destroy_actor(a)
    dst=rig('IK_Skeleton',target,'spine_03')
    sources=[('Manny',load('/Game/Asset/UltimateHitReactionSystem/Demo/Mannequins/Meshes/SKM_Manny'),[
        ('ExplosionFront','/Game/Enemies/DarkKnight/Retarget/A_Source_ExplosionFront'),
        ('HeavyFront','/Game/Enemies/DarkKnight/Retarget/A_Source_HeavyFront')]),
        ('Knight',load('/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full'),[
        ('Attack','/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Attack_01')])]
    for n,source,clips in sources:
        src=rig('IK_'+n,source,'spine_05')
        rt=create('RTG_'+n+'_Skeleton',u.IKRetargeter,u.IKRetargetFactory());c=u.IKRetargeterController.get_controller(rt)
        c.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src);c.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst)
        c.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,source);c.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,target)
        if c.get_num_retarget_ops()==0:c.add_default_ops()
        c.auto_map_chains(u.AutoMapChainType.EXACT,True)
        c.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN);save(rt)
        for suffix,p in clips:
            dest=root+'/Retarget/A_SK_'+suffix
            if E.does_asset_exist(dest):continue
            copy_path=root+'/Retarget/A_Source_'+suffix
            copy=load(copy_path) if E.does_asset_exist(copy_path) else E.duplicate_asset(p,copy_path)
            copy.set_editor_property('additive_anim_type',u.AdditiveAnimationType.AAT_NONE);save(copy)
            args=u.IKRetargetBatchOperationInputs()
            args.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data(copy_path)],source_mesh=source,target_mesh=target,ik_retarget_asset=rt,search='A_Source_',replace='A_SK_',target_path=root+'/Retarget',use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
            result=u.IKRetargetBatchOperation.run_batch_retarget(args);assert len(result)==1
            a=result[0].get_asset();assert a.get_editor_property('skeleton')==target.skeleton;save(a)
            report['assets'].append({'path':a.get_path_name(),'length':a.get_play_length()})
    report['status']='passed'
try:run()
except Exception:report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'retarget.json').write_text(json.dumps(report,indent=2),encoding='utf8')
