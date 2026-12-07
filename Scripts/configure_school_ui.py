"""Configure approved school UI assets through UE, preserving existing layout and fonts."""
import json
from pathlib import Path
import unreal as u
out=Path(u.Paths.project_saved_dir())/'SchoolUI';out.mkdir(parents=True,exist_ok=True)
# Approved correction: elemental ordinary A applies to every damage source.
fire=u.load_asset('/Game/Items/GeneratedEquipment/V2/Affixes/DA_Affix_FireA')
tiers=list(fire.tiers)
for tier in tiers:
 values=tier.values
 bonus=values.damage_bonus
 bonus.import_text(bonus.export_text().replace('AttackSource=BasicAttack','AttackSource=Any'))
 values.set_editor_property('damage_bonus',bonus)
 tier.set_editor_property('values',values)
fire.set_editor_property('tiers',tiers)
assert u.EditorAssetLibrary.save_loaded_asset(fire,False)
path='/Game/Items/Rules/DA_SchoolRules_Prototype'
rules=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else None
if rules is None:
 u.EditorAssetLibrary.make_directory('/Game/Items/Rules')
 factory=u.DataAssetFactory();factory.set_editor_property('data_asset_class',u.UmbraSchoolRules)
 rules=u.AssetToolsHelpers.get_asset_tools().create_asset('DA_SchoolRules_Prototype','/Game/Items/Rules',u.UmbraSchoolRules,factory)
assert rules
registry=u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
affixes=[a.get_asset() for a in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Umbra','UmbraAffixDefinition'))]
u.log('School UI affix count: '+str(len(affixes)))
(out/'affixes.json').write_text(json.dumps({a.get_path_name():[t.export_text() for t in a.tiers] for a in affixes},ensure_ascii=False,indent=2),encoding='utf8')
assert affixes and u.UmbraSkillEditorLibrary.build_prototype_school_references(rules,affixes),'Reference generation must be complete and unambiguous'
assert u.EditorAssetLibrary.save_loaded_asset(rules,False)
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
cdo=u.get_default_object(bp.generated_class());equipment=cdo.get_equipment_component()
old=str(equipment.get_editor_property('school_rules'))
equipment.set_editor_property('school_rules',rules)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.get_default_object(bp.generated_class()).get_equipment_component().school_rules==rules
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
tip=u.load_asset('/Game/UI/Tooltip/WBP_ItemTooltip')
assert u.UmbraSkillEditorLibrary.add_item_school_row(tip)
u.BlueprintEditorLibrary.compile_blueprint(tip)
assert u.EditorAssetLibrary.save_loaded_asset(tip,False)
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(tip)}
assert widgets['SchoolText'].font.export_text()==widgets['ItemTypeText'].font.export_text()
report=dict(rules=rules.get_path_name(),references=len(rules.references),affix_assets=len(affixes),previous_rules=old,school_font=widgets['SchoolText'].font.export_text(),parent=widgets['SchoolText'].get_parent().get_name())
(out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
