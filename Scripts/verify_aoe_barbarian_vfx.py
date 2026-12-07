"""Read-only load/dependency validation of AOE and Barbarian packs in Umbra."""
import unreal as u,json,pathlib,collections
roots=['/Game/Asset/__AoeVFX','/Game/Asset/Barbar'];r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
assets=[a for root in roots for a in r.get_assets_by_path(root,recursive=True)]
report={'roots':roots,'expected_packages':630,'packages':len({str(a.package_name) for a in assets}),'classes':dict(collections.Counter(str(a.asset_class_path.asset_name) for a in assets)),'failed_load':[],'missing_hard':[],'missing_soft':[],'old_dependencies':[],'maps':[],'inventory':[]}
for a in assets:
 p=str(a.package_name);report['inventory'].append({'package':p,'class':str(a.asset_class_path.asset_name)})
 if str(a.asset_class_path.asset_name)=='World':report['maps'].append(p)
 if not a.get_asset():report['failed_load'].append(p)
 for soft in [False,True]:
  opt=u.AssetRegistryDependencyOptions(include_hard_package_references=not soft,include_soft_package_references=soft)
  for d in r.get_dependencies(a.package_name,opt) or []:
   dep=str(d)
   if dep.startswith('/Game/') and not r.get_assets_by_package_name(d):report['missing_soft' if soft else 'missing_hard'].append([p,dep])
   if dep.startswith('/Game/__AoeVFX/') or dep.startswith('/Game/Barbar/'):report['old_dependencies'].append([p,dep])
report['passed']=report['packages']==630 and not report['failed_load'] and not report['missing_hard'] and not report['old_dependencies']
out=pathlib.Path(u.Paths.project_saved_dir())/'AoeBarbarianImport';out.mkdir(exist_ok=True)
(out/'target-validation.json').write_text(json.dumps(report,indent=2))
assert report['passed'],report
u.log('AOE_BARBARIAN_VALIDATION_PASSED')

