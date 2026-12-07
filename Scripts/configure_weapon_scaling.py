"""Explicit migration of missing weapon scaling; does not alter damage ranges or item instances."""
import unreal as u,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
import weapon_scaling_tuning as t
lib=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
curve=u.load_asset(t.ROOT+'/CT_WeaponAttributeBenefit')
if not curve:curve=tools.create_asset('CT_WeaponAttributeBenefit',t.ROOT,u.CurveTable,u.CurveTableFactory())
csv='Name,'+','.join(str(i) for i in range(100))+'\n'
csv+='\n'.join(p+','+','.join(str(t.benefit(i,p in ('Intelligence','Faith'))) for i in range(100)) for p in t.PRIMARY)+'\n'
assert u.UmbraSkillEditorLibrary.fill_balance_curve_table(curve,csv)
assert lib.save_loaded_asset(curve,False)
rules=u.load_asset(t.RULE_PATH)
if not rules:
 f=u.DataAssetFactory();f.set_editor_property('data_asset_class',u.UmbraWeaponScalingRules)
 rules=tools.create_asset('DA_WeaponScaling',t.ROOT,u.UmbraWeaponScalingRules,f)
rules.set_editor_properties(dict(grade_coefficients={getattr(u.UmbraScalingGrade,k):v for k,v in t.COEFFICIENTS.items()},
 benefit_table=curve,benefit_rows={getattr(u.UmbraPrimaryAttribute,p.upper()):p for p in t.PRIMARY},physical_k=100.,magical_k=100.,
 upgrade_scaling_per_level=t.UPGRADE_PER_LEVEL,maximum_scaling_upgrade=t.MAX_UPGRADE))
assert lib.save_loaded_asset(rules,False)
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
report={'updated':[],'preserved_legacy':[],'rules':rules.get_path_name()}
for a in reg.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraWeaponProfile')):
 path=str(a.package_name)
 if not path.startswith('/Game/Items/'):continue
 w=a.get_asset();d=w.damage
 if any(ch.scaling for ch in d.channels):report['preserved_legacy'].append(path);continue
 kind=w.get_name().removeprefix('DA_Weapon_');school='/SchoolPilot/' in path
 values=t.fields(d,kind,school)
 w.set_editor_properties(values)
 # Update only the approved fields in the original importer recipe, preserving provenance/version.
 for key in lib.get_metadata_tag_values(w):
  raw=lib.get_metadata_tag(w,key)
  if '"fields"' in raw and '"version"' in raw:
   try:recipe=json.loads(raw)
   except ValueError:continue
   if 'damage' not in recipe.get('fields',{}):continue
   for k,v in values.items():recipe['fields'][k]=v.export_text()
   lib.set_metadata_tag(w,key,json.dumps(recipe,sort_keys=True,ensure_ascii=False))
 assert lib.save_loaded_asset(w,False),path
 report['updated'].append({'path':path,'grades':t.grades(kind,school),'damage':w.damage.export_text()})
Path(u.Paths.project_saved_dir(),'WeaponScaling').mkdir(exist_ok=True)
Path(u.Paths.project_saved_dir(),'WeaponScaling','assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('WEAPON_SCALING_COMPLETE '+str(len(report['updated'])))
u.SystemLibrary.quit_editor()
