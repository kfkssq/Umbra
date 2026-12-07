"""Keep the full-resolution coin pile at a readable 50 cm width."""
import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir());out=root/'Saved/GoldDrop';out.mkdir(exist_ok=True)
assets=u.EditorAssetLibrary.list_assets('/Game/Asset/TevyGoldCoinPile/LOD0',True,False)
mesh=next(u.load_asset(p) for p in assets if str(u.EditorAssetLibrary.find_asset_data(p).asset_class_path.asset_name)=='StaticMesh')
b=mesh.get_bounds();scale=50/max(b.box_extent.x*2,b.box_extent.y*2)
item=u.load_asset('/Game/Items/Currency/DA_Gold')
item.set_editor_properties(dict(world_drop_mesh=mesh,world_drop_scale=u.Vector(scale,scale,scale),world_drop_offset=u.Vector(-b.origin.x*scale,-b.origin.y*scale,(b.box_extent.z-b.origin.z)*scale)))
assert u.EditorAssetLibrary.save_loaded_asset(item,False)
(out/'configuration.json').write_text(json.dumps(dict(mesh=mesh.get_path_name(),width_cm=50,scale=scale,bounds=str(b),offset=str(item.world_drop_offset),delay=u.get_default_object(u.UmbraGoldPickup).get_editor_property('auto_collect_delay')),indent=2),encoding='utf8')
