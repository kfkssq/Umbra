"""Approved overhead icons and poison bindings; burning remains preview-only."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'StatusImplementation'
out.mkdir(exist_ok=True)
icons=[u.load_asset(p) for p in [
 '/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_fire',
 '/Game/Asset/fantasy_gui_4/textures/icons/silver/fg4_iconsSilver_snow',
 '/Game/Asset/fantasy_gui_4/sources/png/icons/flat/fg4_iconsFlat_drop_result']]
assert all(icons)
assert u.UmbraSkillEditorLibrary.configure_enemy_status_icons(*icons)
paths=['/Game/Blueprints/Enemies/BP_Enemy_Melee_01',
 '/Game/Enemies/DarkKnight/BP_Enemy_ARPGDarkKnight',
 '/Game/Enemies/DarkKnight/BP_KnightNormal','/Game/Enemies/DarkKnight/BP_KnightElite',
 '/Game/Enemies/Skeleton/BP_SkeletonNormal','/Game/Enemies/Skeleton/BP_SkeletonElite']
poison=u.load_asset('/Game/Combat/Elements/Poison/M_PoisonBaked');assert poison,'Run configure_baked_poison.py first'
poison_mesh=u.load_asset('/Engine/BasicShapes/Plane');assert poison_mesh
report=[]
for path in paths:
 bp=u.load_asset(path);assert bp,path
 c=u.get_default_object(bp.generated_class());s=c.get_editor_property('statuses')
 s.set_editor_property('poisoned_effect',None)
 s.set_editor_property('poisoned_effect_parameters',{})
 s.set_editor_property('poisoned_baked_mesh',poison_mesh)
 s.set_editor_property('poisoned_baked_material',poison)
 s.set_editor_property('poisoned_baked_size',260.)
 s.set_editor_property('poisoned_fade_in',.8)
 # Relative capsule coordinates inherit actor scale, including elite scale.
 half=c.get_component_by_class(u.CapsuleComponent).get_unscaled_capsule_half_height()
 s.set_editor_property('effect_offset',u.Vector(0,0,-half))
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 report.append({'path':path,'poison':poison.get_path_name(),'offset_z':-half})
# Retain approved frost implementation; do not attach provisional fire to production enemies.
preview='/Game/Combat/Elements/NS_BurningStatus_Preview'
if not u.EditorAssetLibrary.does_asset_exist(preview):
 assert u.EditorAssetLibrary.duplicate_asset('/Game/Asset/SlashTrailElemental/Niagara/Aura/NS_AuraFX_Fire',preview)
assert u.EditorAssetLibrary.save_loaded_asset(u.load_asset(preview),False)
(out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('STATUS_PRESENTATION_CONFIGURED')
