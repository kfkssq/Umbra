"""User tuning: Poison 10s, Fire 7.5s, Cold 5s. Audit UI brushes without changing art."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'StatusDurationColor'
out.mkdir(exist_ok=True)
report={'enemies':[],'periodic':[],'icons':[],'icon_defaults':[]}
panel=u.load_asset('/Game/UI/HUD/WBP_EnemyTargetPanel')
defaults=u.get_default_object(panel.generated_class())
for key,path in [('burning_icon','/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_fire'),
 ('frozen_icon','/Game/Asset/fantasy_gui_4/textures/icons/silver/fg4_iconsSilver_snow'),
 ('poisoned_icon','/Game/Asset/fantasy_gui_4/sources/png/icons/flat/fg4_iconsFlat_drop_result')]:
 old=defaults.get_editor_property(key)
 report['icon_defaults'].append(dict(key=key,previous=old.get_path_name() if old else None))
 if not old:defaults.set_editor_property(key,u.load_asset(path))
assert u.EditorAssetLibrary.save_loaded_asset(panel,False)
values={'frozen_duration':5.,'burning_duration':7.5,'poisoned_duration':10.}
paths=['/Game/Blueprints/Enemies/BP_Enemy_Melee_01','/Game/Enemies/DarkKnight/BP_Enemy_ARPGDarkKnight',
 '/Game/Enemies/DarkKnight/BP_KnightNormal','/Game/Enemies/DarkKnight/BP_KnightElite',
 '/Game/Enemies/Skeleton/BP_SkeletonNormal','/Game/Enemies/Skeleton/BP_SkeletonElite']
for path in paths:
 bp=u.load_asset(path); s=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
 for key,val in values.items():s.set_editor_property(key,val)
 u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 s=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
 report['enemies'].append(dict(path=path,values={k:s.get_editor_property(k) for k in values}))
for path in u.EditorAssetLibrary.list_assets('/Game/Skills',recursive=True,include_folder=False):
 asset=u.load_asset(path)
 if not isinstance(asset,u.UmbraSweepDefinition):continue
 formulas=asset.get_editor_property('enchantment_damage');changed=False
 # Legacy tooltip field is not the runtime duration source, but must not still say 3s.
 if asset.get_editor_property('burning_duration')>0:
  asset.set_editor_property('burning_duration',7.5);changed=True
 for element,seconds in [(u.UmbraWeaponDamageType.FIRE,7.5),(u.UmbraWeaponDamageType.POISON,10.),(u.UmbraWeaponDamageType.COLD,5.)]:
  if element not in formulas:continue
  f=formulas[element]
  if f.delivery!=u.UmbraEnchantmentDelivery.PERIODIC:continue
  old=f.duration
  # Explicit user request is a constant time at every skill level.
  f.set_editor_property('duration',u.ScalableFloat(value=seconds));formulas[element]=f;changed=True
  report['periodic'].append(dict(path=path,element=str(element),old=str(old),seconds=seconds))
 if changed:
  asset.set_editor_property('enchantment_damage',formulas);assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
for path in ['/Game/UI/HUD/WBP_EnemyTargetPanel','/Game/Asset/fantasy_gui_4/widgets/templates/item/W_Buff']:
 bp=u.load_asset(path)
 for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
  if not isinstance(w,u.Image):continue
  resource=w.get_editor_property('brush').get_editor_property('resource_object')
  row=dict(bp=path,name=w.get_name(),color=str(w.get_editor_property('color_and_opacity')),resource=resource.get_path_name() if resource else None)
  if isinstance(resource,u.MaterialInterface):
   row['vectors']=[str(n) for n in u.MaterialEditingLibrary.get_vector_parameter_names(resource)]
  report['icons'].append(row)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.SystemLibrary.quit_editor()
