import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ForgeUpgrade';out.mkdir(exist_ok=True)
rows=[]
for path in u.EditorAssetLibrary.list_assets('/Game/Items/NativeAccessoriesV1',recursive=True,include_folder=False):
 if '/DA_Item_' not in path:continue
 item=u.load_asset(path)
 if isinstance(item,u.UmbraItemDefinition) and item.item_category==u.UmbraItemCategory.MATERIAL:
  rows.append(dict(path=path,id=str(item.definition_id),name=str(item.display_name),stack=item.stackable_material,icon=item.icon.get_path_name() if item.icon else '',description=str(item.flavor_text)))
(out/'materials-before.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
