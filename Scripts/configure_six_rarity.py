"""Restore imported provenance and six-quality rules without rerunning balance authoring."""
import unreal as u, json, sys
from pathlib import Path
root = Path(u.Paths.project_dir())
sys.path.insert(0, str(root/'Scripts'))
from six_rarity_authoring import source_rank, configure_profile
lib = u.EditorAssetLibrary
out = root/'Saved/SixRarity'; out.mkdir(exist_ok=True)
profile = u.load_asset('/Game/Balance/V1/DA_Generation_Equipment')
items = {}
for folder in ('/Game/Balance/V1', '/Game/Items'):
    for path in lib.list_assets(folder, True, False):
        if '/DA_Item_' not in path: continue
        item = u.load_asset(path)
        if isinstance(item, u.UmbraItemDefinition) and item.generation_profile == profile:
            items[item.get_path_name()] = item
prepared = []
for path,item in sorted(items.items()):
    rank, origin = source_rank(item)
    assert rank in (-1,0,1,2,3), (path,rank)
    prepared.append((item,rank,origin))
assert prepared
report = {'items':[], 'saved':[], 'old_profile':[r.export_text() for r in profile.rarities]}
for item,rank,origin in prepared:
    report['items'].append({'path':item.get_path_name(),'before':item.source_rarity,'after':rank,'source':origin})
    if item.source_rarity != rank:
        item.set_editor_property('source_rarity',rank)
        assert lib.save_loaded_asset(item,False),item.get_path_name()
        report['saved'].append(item.get_path_name())
configure_profile(profile)
assert lib.save_loaded_asset(profile,False)
report['saved'].append(profile.get_path_name())
report['new_profile']=[r.export_text() for r in profile.rarities]
report['result']='passed'
(out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('SIX_RARITY_MIGRATION_OK '+str(len(prepared)))
