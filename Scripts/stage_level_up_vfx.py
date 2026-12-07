"""Run only in the staging project: relocate original package paths via Editor."""
import unreal as u
import json
from pathlib import Path
r=u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
assert u.EditorAssetLibrary.does_directory_exist('/Game/Vefects')
assert u.EditorAssetLibrary.rename_directory('/Game/Vefects','/Game/Asset/Vefects')
assert u.EditorAssetLibrary.save_directory('/Game/Asset/Vefects',False,True)
assets=r.get_assets_by_path('/Game/Asset/Vefects',recursive=True)
report=[]
for a in assets:
    obj=a.get_asset()
    assert obj, str(a.package_name)
    row=dict(path=str(a.package_name),type=str(a.asset_class_path.asset_name))
    if isinstance(obj,u.MaterialParameterCollection):
        row['vectors']=[str(p) for p in obj.get_editor_property('vector_parameters')]
    if isinstance(obj,u.NiagaraSystem):
        row['parameters']=str(obj.get_exposed_parameters()) if hasattr(obj,'get_exposed_parameters') else ''
    report.append(row)
Path(u.Paths.project_dir(),'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('LEVEL_UP_STAGE_DONE')
