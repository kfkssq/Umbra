"""Complete directional hit reactions, project copies only; no source pack mutation."""
import unreal as u,json,traceback
from pathlib import Path
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.UmbraEnemyRecoveryEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyKnockback';out.mkdir(exist_ok=True)
report={'clips':[],'defaults':[]}
def load(p):
 a=u.load_asset(p);assert a,p
 return a
def save(a):assert E.save_loaded_asset(a,False)
def run():
 dk='/Game/Enemies/DarkKnight';sk='/Game/Enemies/Skeleton';vendor='/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male'
 source_mesh=load(vendor+'/Meshes/SKM_DKM_Full');target_mesh=load('/Game/Asset/Undead_Knight/Mesh/SK_Undead_Knight')
 rig=load(sk+'/Retarget/RTG_Knight_Skeleton');profiles=[load(dk+'/DA_DarkKnightRecovery'),load(sk+'/DA_SkeletonRecovery')]
 for side,suffix,prop in [('Front','Fwd','knockback'),('Back','Bwd','knockback_from_back'),('Left','Left','knockback_from_left'),('Right','Right','knockback_from_right')]:
  src=load(vendor+'/Animations/Anim_DKM_Hit_Alert_'+suffix)
  p=dk+'/Animation/A_DK_Recoil'+side
  if E.does_asset_exist(p):knight=load(p)
  else:
   knight=L.bake_clip(src,p,0.,src.get_play_length(),1.);assert knight
   assert L.fix_recovery_weapon_track(knight,load(vendor+'/Animations/Anim_DKM_Idle_Alert'))
  copy_path=sk+'/Retarget/A_Source_Recoil'+side
  copy=load(copy_path) if E.does_asset_exist(copy_path) else E.duplicate_asset(src.get_path_name(),copy_path);save(copy)
  p=sk+'/Retarget/A_SK_Recoil'+side
  if not E.does_asset_exist(p):
   args=u.IKRetargetBatchOperationInputs();args.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data(copy_path)],source_mesh=source_mesh,target_mesh=target_mesh,ik_retarget_asset=rig,search='A_Source_',replace='A_SK_',target_path=sk+'/Retarget',use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
   result=u.IKRetargetBatchOperation.run_batch_retarget(args);assert len(result)==1;save(result[0].get_asset())
  retarget=load(p);p=sk+'/Animation/A_SK_Recoil'+side
  skeleton=load(p) if E.does_asset_exist(p) else L.bake_clip(retarget,p,0.,retarget.get_play_length(),1.);assert skeleton
  p=sk+'/Animation/A_SK_Recoil'+side+'Matched'
  skeleton=load(p) if E.does_asset_exist(p) else L.bake_recoil_on_idle(skeleton,load('/Game/Asset/Undead_Knight/Animation/Anim_Undead_Knight_Third_Person_Idle'),p);assert skeleton
  for profile,clip in zip(profiles,[knight,skeleton]):profile.set_editor_property(prop,clip)
  report['clips'].append({'side':side,'knight':knight.get_path_name(),'skeleton':skeleton.get_path_name(),'duration':knight.get_play_length()})
 for profile in profiles:
  profile.set_editor_properties(dict(knockback_duration=0.,knockback_travel_duration=.16));save(profile)
 # Ordinary settled hits use a 16cm impulse; explicit skill speed remains separately tunable.
 for folder,name in [(dk,'BP_Enemy_ARPGDarkKnight'),(dk,'BP_KnightNormal'),(dk,'BP_KnightElite'),(sk,'BP_SkeletonNormal'),(sk,'BP_SkeletonElite')]:
  b=load(folder+'/'+name);c=u.get_default_object(b.generated_class()).get_component_by_class(u.UmbraEnemyControlComponent)
  if abs(c.get_editor_property('broken_poise_knockback_speed')-200.)>.01:
   c.set_editor_property('broken_poise_knockback_speed',200.);u.BlueprintEditorLibrary.compile_blueprint(b);save(b)
  report['defaults'].append({'bp':b.get_path_name(),'speed':200.})
 report['result']='passed'
try:run()
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
