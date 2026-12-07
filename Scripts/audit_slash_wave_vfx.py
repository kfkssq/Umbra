import unreal as u,json
from pathlib import Path
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True);rows=[]
for name in ['NS_SonicBlade','NS_SonicMoonPray','NS_Hit_Blade']:
 o=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/'+name);row=dict(name=name,methods=[s for s in dir(o) if 'param' in s.lower() or 'emitter' in s.lower()])
 try:
  v=o.get_editor_property('exposed_parameters');row['parameters']=str(v);row['fields']=dir(v)
 except Exception as e:row['error']=str(e)
 row['dependencies']=[str(x) for x in r.get_dependencies(o.get_outermost().get_name(),u.AssetRegistryDependencyOptions(include_hard_package_references=True))]
 rows.append(row)
Path(u.Paths.project_saved_dir(),'SlashWaveVFX','audit.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
