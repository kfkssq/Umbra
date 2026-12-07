"""Approved 01/02 maintenance, stage selected explicitly; all asset writes use UE APIs."""
import unreal as u,json,gzip,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/ResourceReduction20261208'
plan=json.loads((out/'approved-plan.json').read_text(encoding='utf8'))
backup=json.loads((out/'backup-manifest.json').read_text(encoding='utf8'));assert len(backup)==2622
lib=u.UmbraAssetOrganizationLibrary
stage=next((x.split('=',1)[1] for x in u.SystemLibrary.get_command_line().split() if x.startswith('-ReductionStage=')),'preflight')
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
def packages(prefix):return {str(a.package_name) for a in registry.get_assets_by_path(prefix,recursive=True)}
def state(package):
 result={}
 for row in lib.inspect_dependency_references(package,['*']):
  owner,prop,value=row.split(' | ',2)
  key=(owner+' | '+prop).replace('/Game/Asset/HallowedDepths/Demo/Characters/Mannequins/','/Game/Asset/TeleportationFX/RecoveredManny/')
  value=value.replace('/Game/Asset/HallowedDepths/Demo/Characters/Mannequins/','/Game/Asset/TeleportationFX/RecoveredManny/')
  result[key]=hashlib.sha256(value.encode('utf8')).hexdigest()
 return result
def savejson(name,data):(out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
if stage=='move':
 before={}
 snapshot=out/'migration-before.json.gz'
 if snapshot.exists():
  with gzip.open(snapshot,'rt',encoding='utf8') as f:before=json.load(f)
 else:
  for old,new in plan['move'].items():before[new]=state(old)
  before[plan['external_mesh']]=state(plan['external_mesh'])
  with gzip.open(snapshot,'wt',encoding='utf8') as f:json.dump(before,f)
 pending=[old for old,new in plan['move'].items() if not u.EditorAssetLibrary.does_asset_exist(new)]
 assert lib.relocate_hallowed_manny_dependencies(pending),'Editor relocation failed'
 asset=u.load_asset(plan['external_mesh']);assert asset
 assert u.EditorAssetLibrary.save_loaded_asset(asset,True)
 changes=[]
 for package,original in before.items():
  current=state(package)
  differences=[k for k in original.keys()|current.keys() if original.get(k)!=current.get(k)]
  protected=[k for k in differences if k.endswith((' | EffectiveRetargetPose',' | ReferenceSkeleton',' | PoseContainer',' | RetargetSourceAssetReferencePose'))]
  changes.append(dict(package=package,differences=differences,protected_differences=protected))
 savejson('migration-result.json',dict(changes=changes,remaining_old=sorted(packages('/Game/Asset/HallowedDepths'))))
 assert not any(x['protected_differences'] for x in changes),'Protected pose or reference skeleton changed'
 u.log('RESOURCE_MIGRATION_COMPLETE')
elif stage in ('delete_hallowed','delete_gideon'):
 targets=packages('/Game/Asset/HallowedDepths') if stage=='delete_hallowed' else packages('/Game/ParagonGideon')&set(plan['gideon_remove'])
 approved=set(plan['hallowed'] if stage=='delete_hallowed' else plan['gideon_remove'])
 assert targets<=approved
 assert all(u.EditorAssetLibrary.does_asset_exist(p) for p in plan['move'].values()),'Required migrated assets missing'
 options=u.AssetRegistryDependencyOptions(True,True,True,True,True)
 external={}
 for asset in registry.get_assets_by_path('/Game',recursive=True):
  package=str(asset.package_name)
  if package in targets:continue
  refs={str(p) for p in registry.get_dependencies(package,options) or []}&targets
  if refs:external[package]=sorted(refs)
 savejson(stage+'-preflight.json',dict(targets=sorted(targets),external=external))
 assert not external,external
 result=lib.delete_retired_hallowed_and_gideon_packages(sorted(targets))
 remaining=[p for p in targets if (root/'Content'/(p[6:]+'.uasset')).exists() or (root/'Content'/(p[6:]+'.umap')).exists()]
 savejson(stage+'-result.json',dict(editor_result=result,targets=len(targets),remaining=remaining))
 assert result>=0 and not remaining,(result,len(remaining))
 u.log('RESOURCE_DELETION_COMPLETE '+stage)
else:
 savejson('execution-preflight.json',dict(hallowed=len(packages('/Game/Asset/HallowedDepths')),gideon=len(packages('/Game/ParagonGideon')),backup_files=len(backup)))
