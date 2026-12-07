"""UE-only: remove primary candidates; retain old definitions and instance payloads."""
import unreal as u,json
from pathlib import Path
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
changed=[];audit=[]
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraAffixPool')):
 path=str(data.package_name)
 if not path.startswith(('/Game/Items/','/Game/Balance/')) or '/Tests/' in path:continue
 pool=data.get_asset();before=list(pool.entries)
 removed=[e for e in before if e.affix and any(t.values.kind==u.UmbraAffixKind.PRIMARY for t in e.affix.tiers)]
 if removed:
  pool.set_editor_property('entries',[e for e in before if e not in removed])
  assert u.EditorAssetLibrary.save_loaded_asset(pool,False);changed.append(pool)
 assert not any(e.affix and any(t.values.kind==u.UmbraAffixKind.PRIMARY for t in e.affix.tiers) for e in pool.entries)
 audit.append(dict(pool=path,before=len(before),after=len(pool.entries),removed=[str(e.affix.affix_id) for e in removed]))
versions=[]
for data in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraItemGenerationProfile')):
 path=str(data.package_name)
 if not path.startswith(('/Game/Items/','/Game/Balance/')) or '/Tests/' in path:continue
 p=data.get_asset()
 if p.pool in changed:
  p.set_editor_property('rules_version',p.rules_version+1);assert u.EditorAssetLibrary.save_loaded_asset(p,False)
  versions.append(dict(profile=path,version=p.rules_version))
formal=u.load_asset('/Game/Balance/V1/DA_AffixPool');assert len(formal.entries)==41
out=Path(u.Paths.project_saved_dir())/'RemovePrimaryAffixes';out.mkdir(exist_ok=True)
(out/'assets.json').write_text(json.dumps(dict(pools=audit,profiles=versions),ensure_ascii=False,indent=2),encoding='utf-8')
u.log('PRIMARY_AFFIXES_REMOVED pools='+str(len(changed))+' formal_count=41')
