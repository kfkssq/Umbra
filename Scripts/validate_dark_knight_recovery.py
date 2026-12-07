import unreal as u,json,runpy
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
runpy.run_path(str(root/'Scripts/configure_dark_knight_recovery.py'))
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
report={'missing':[],'redirectors':[],'count':0}
for a in r.get_assets_by_path('/Game/Enemies/DarkKnight',recursive=True):
 report['count']+=1
 if str(a.asset_class_path.asset_name)=='ObjectRedirector':report['redirectors'].append(str(a.package_name))
 for d in r.get_dependencies(a.package_name,opts):
  if str(d).startswith('/Game/') and not u.EditorAssetLibrary.does_asset_exist(str(d)):report['missing'].append([str(a.package_name),str(d)])
(root/'Saved/DarkKnightRecovery/verification.json').write_text(json.dumps(report,indent=2))
assert not report['missing'] and not report['redirectors'],report
runpy.run_path(str(root/'Scripts/smoke_dark_knight_recovery.py'))
