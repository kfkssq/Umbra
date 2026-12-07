"""Promote the visually reviewed native-stride candidate, preserving all other defaults."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueEvadeRepair';E=u.EditorAssetLibrary
baseline=json.loads((out/'formal_baseline_hashes.json').read_text(encoding='utf-8-sig'))
for path,digest in baseline.items():
 assert hashlib.sha256((root/path).read_bytes()).hexdigest().upper()==digest,'Concurrent edit: '+path
evidence=json.loads((out/'NativeCandidateR2/evidence.json').read_text(encoding='utf8'))
review=json.loads((out/'NativeCandidateR2/visual_review.json').read_text(encoding='utf8'))
assert evidence['result']=='recorded' and review['suitable_for_application'] is True
bp=E.load_asset('/Game/Characters/Rogue/BP_Sparrow');psbp=E.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState')
c=u.get_default_object(bp.generated_class());ps=u.get_default_object(psbp.generated_class());sc=ps.survival_component
before={'anim_class':c.mesh.anim_class.get_path_name(),'mesh':c.mesh.get_skeletal_mesh_asset().get_path_name(),'dash_montage':sc.get_editor_property('dash_montage').get_path_name(),'authored_timing':sc.get_editor_property('use_authored_dash_timing'),'duration':ps.initial_skill_slots[7].definition.dash_duration,'distance':ps.initial_skill_slots[7].definition.dash_distance}
assert before['anim_class']=='/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6.ABP_SparrowTravelStep6_C'
assert before['dash_montage']=='/Game/Characters/Rogue/Animation/AM_SparrowEvade.AM_SparrowEvade'
backups=[]
for asset in [bp,psbp]:
 path='/Game/Characters/Rogue/Review/EvadeRollback_20261205/'+asset.get_name()+'_BeforeNativeEvade'
 assert not E.does_asset_exist(path),'Rollback snapshot already exists; inspect before retry'
 backup=E.duplicate_asset(asset.get_path_name().split('.')[0],path);assert backup and E.save_loaded_asset(backup,False)
 backups.append(path)
(out/'application_before.json').write_text(json.dumps(dict(before=before,backups=backups),indent=2),encoding='utf8')
abp=E.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6_EvadeNative')
montage=E.load_asset('/Game/Characters/Rogue/Animation/EvadeRepairNative/AM_RogueEvadeLowBow')
assert abp and montage
c.mesh.set_anim_instance_class(abp.generated_class())
sc.set_editor_properties(dict(dash_montage=montage,use_authored_dash_timing=True))
for asset in [bp,psbp]:
 u.BlueprintEditorLibrary.compile_blueprint(asset);assert E.save_loaded_asset(asset,False)
c=u.get_default_object(bp.generated_class());ps=u.get_default_object(psbp.generated_class())
assert c.mesh.get_skeletal_mesh_asset().get_path_name()==before['mesh']
assert ps.initial_skill_slots[7].definition.dash_duration==before['duration']
assert ps.initial_skill_slots[7].definition.dash_distance==before['distance']
(out/'application.json').write_text(json.dumps(dict(result='applied_pending_formal_regression',before=before,backups=backups,anim_class=c.mesh.anim_class.get_path_name(),dash_montage=ps.survival_component.get_editor_property('dash_montage').get_path_name(),authored_timing=ps.survival_component.get_editor_property('use_authored_dash_timing')),indent=2),encoding='utf8')
