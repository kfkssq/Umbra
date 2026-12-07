"""Import selected CC0 assets and configure currency, HUD and central pickup sound."""
import unreal as u
from pathlib import Path
import json,hashlib
root=Path(u.Paths.project_dir()).resolve();dest='/Game/Asset/TevyGoldCoinPile'
tools=u.AssetToolsHelpers.get_asset_tools();out=root/'Saved/GoldCurrency';out.mkdir(exist_ok=True)
meshes=[]
for lod in (0,1):
    folder=dest+'/LOD'+str(lod)
    assets=u.EditorAssetLibrary.list_assets(folder,True,False)
    found=[u.load_asset(p) for p in assets if u.EditorAssetLibrary.find_asset_data(p).asset_class_path.asset_name=='StaticMesh']
    if not found:
        task=u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(root/f'SourceAssets/TevyGoldCoinPile/gold_coin_pile_lod{lod}_UE.glb'),
            destination_path=folder,automated=True,save=True))
        tools.import_asset_tasks([task])
        found=[u.load_asset(p) for p in task.imported_object_paths if isinstance(u.load_asset(p),u.StaticMesh)]
    assert len(found)==1,found
    meshes.append(found[0])
mesh=meshes[0];bounds=mesh.get_bounds();scale=50/max(bounds.box_extent.x*2,bounds.box_extent.y*2)
item_path='/Game/Items/Currency/DA_Gold'
item=u.load_asset(item_path) if u.EditorAssetLibrary.does_asset_exist(item_path) else None
if not item:
    factory=u.DataAssetFactory();factory.set_editor_property('data_asset_class',u.UmbraItemDefinition)
    item=tools.create_asset('DA_Gold','/Game/Items/Currency',u.UmbraItemDefinition,factory)
item.set_editor_properties(dict(definition_id='Currency.Gold',display_name='金币',item_category=u.UmbraItemCategory.CURRENCY,
    equipping_enabled=False,allowed_slots=[],rarity=u.UmbraItemRarity.COMMON,
    flavor_text='通用货币。拾取后自动合并到背包中的金币堆。',
    world_drop_mesh=mesh,world_drop_scale=u.Vector(scale,scale,scale),
    world_drop_offset=u.Vector(-bounds.origin.x*scale,-bounds.origin.y*scale,(bounds.box_extent.z-bounds.origin.z)*scale)))
assert u.EditorAssetLibrary.save_loaded_asset(item,False)

# Keep the approved gold-only recording and ordinary pickup separation on re-import.
import runpy
runpy.run_path(str(root/'Scripts/configure_gold_pickup_audio.py'))
sound=u.load_asset('/Game/Asset/DownloadedAudio/Freesound/RalphWhitehead/SW_CoinBagPickupDrop')
bp=u.load_asset('/Game/UI/HUD/WBP_PlayerExperienceBar')
for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
    if w.get_name()=='ValueText':w.set_text('');w.set_visibility(u.SlateVisibility.COLLAPSED)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
report=dict(meshes=[m.get_path_name() for m in meshes],scale=scale,width_cm=50,
            definition=item.get_path_name(),sound=sound.get_path_name(),source='https://tevy.dev/models/gold-coin-pile',license='CC0 1.0')
report['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'SourceAssets/TevyGoldCoinPile').glob('*.glb')}
(out/'import.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('GOLD_CURRENCY_IMPORTED')
