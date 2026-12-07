import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
cdo=u.get_default_object(bp.generated_class())
rows=[]
for slot in cdo.get_editor_property('initial_skill_slots'):
 d=slot.definition
 fields=['display_name','execution','use_level_damage','base_hit_damage','enchantment_damage','enchantment_conversion_share','enchantment_extra_ap','base_damage_is_cast_total','damage','use_lava_total_growth','lava_total_base','lava_total_ap_coefficient','recovery_lava_duration','recovery_burn_interval','use_guard_growth','guard_base','guard_ap_coefficient','guard_max_health_coefficient','guard_armor','guard_physical_resistance','guard_duration','heal_max_health_fraction','focus_critical_chance','focus_duration']
 rows.append(dict(path=d.get_path_name(),input=str(slot.input_tag),values={k:str(d.get_editor_property(k)) for k in fields}))
styles=[]
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
for a in reg.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraSchoolBannerStyles')):
 obj=a.get_asset();styles.append(dict(path=obj.get_path_name(),schools=str(obj.schools)))
Path(u.Paths.project_dir(),'Docs','SkillAssetAudit.json').write_text(json.dumps(dict(skills=rows,banner_styles=styles),ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
