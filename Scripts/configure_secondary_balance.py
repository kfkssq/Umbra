import unreal as u,sys,runpy,json
from pathlib import Path
scripts=Path(u.Paths.project_dir())/'Scripts';sys.path.insert(0,str(scripts))
from secondary_balance_authoring import author_secondary_affixes
added=author_secondary_affixes();pool=u.load_asset('/Game/Balance/V1/DA_AffixPool')
ids={str(a.affix_id) for a in added}
entries=[e for e in pool.entries if str(e.affix.affix_id) not in ids and not any(t.values.kind==u.UmbraAffixKind.PRIMARY for t in e.affix.tiers)]
for a in added:
 e=u.UmbraAffixPoolEntry();e.set_editor_property('affix',a);e.set_editor_property('weight',1.);entries.append(e)
pool.set_editor_property('entries',entries);assert u.EditorAssetLibrary.save_loaded_asset(pool,False)
profile=u.load_asset('/Game/Balance/V1/DA_Generation_Equipment');profile.set_editor_property('rules_version',max(1003,profile.rules_version));assert u.EditorAssetLibrary.save_loaded_asset(profile,False)
assert len(entries)==41
runpy.run_path(str(scripts/'configure_starter_preview.py'),run_name='__main__')
u.log('SECONDARY_FORMAL_POOL_SAVED 41 affixes; 11 secondary samples')
