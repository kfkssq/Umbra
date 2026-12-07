"""UE 5.8: Greystone-only weighted evade and additive starter talismans."""
import json
from pathlib import Path
import unreal as u

E = u.EditorAssetLibrary
T = u.AssetToolsHelpers.get_asset_tools()
base = '/Game/Skills/Survival'
out = Path(u.Paths.project_saved_dir()) / 'GreystoneEvade'
out.mkdir(exist_ok=True)

def load(path):
    obj = u.load_asset(path)
    assert obj, path
    return obj

def clone(path, source):
    return load(path) if E.does_asset_exist(path) else T.duplicate_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], source)

def save(obj):
    assert E.save_loaded_asset(obj, False), obj

source = load(base + '/Animation/AS_Greystone_Evade')
idle = load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Idle')
anim = clone(base + '/Animation/AS_Greystone_Evade_Weighted', source)
curve = clone(base + '/C_GreystoneEvadeProgress', load(base + '/C_EvadeProgress'))
assert u.UmbraSurvivalTestLibrary.author_greystone_evade(source, idle, anim, curve)
save(anim)
save(curve)
montage = clone(base + '/Animation/AM_GreystoneEvade_Weighted', load(base + '/Animation/AM_Evade'))
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage, anim, 1)
assert u.UmbraSurvivalTestLibrary.configure_survival_montage(montage)
blend = montage.get_editor_property('blend_in')
blend.set_editor_property('blend_time', .06)
montage.set_editor_property('blend_in', blend)
blend = montage.get_editor_property('blend_out')
blend.set_editor_property('blend_time', .12)
montage.set_editor_property('blend_out', blend)
save(montage)
dash = clone(base + '/DA_GreystoneEvade', load(base + '/DA_BlinkDash'))
dash.set_editor_properties(dict(dash_distance=500., dash_duration=.55, dash_progress_curve=curve))
save(dash)
bp = load('/Game/Blueprints/Player/BP_UmbraPlayerState')
state = u.get_default_object(bp.generated_class())
slots = list(state.initial_skill_slots)
slots[7].set_editor_property('definition', dash)
state.set_editor_property('initial_skill_slots', slots)
state.survival_component.set_editor_properties(dict(dash_montage=montage, use_authored_dash_timing=True))

# Duplicate the existing formal single-school starter profile, preserving its tier/budget identity.
table = load('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
accessory = next(t.item_definition for c in table.categories for g in c.types for t in g.templates
                 if t.item_definition and t.item_definition.item_category == u.UmbraItemCategory.ACCESSORY)
kit = []
for element, label in zip(['Fire', 'Lightning', 'Cold', 'Radiant', 'Poison', 'Shadow'], ['火焰', '雷电', '寒冷', '光耀', '毒素', '暗影']):
    original = load('/Game/Balance/StarterPreview/DA_Item_Head' + element)
    item = clone('/Game/Balance/StarterPreview/DA_Item_EvadeTalisman' + element, accessory)
    item.set_editor_properties(dict(definition_id='StarterPreview.EvadeTalisman' + element,
        display_name='[验证] ' + label + '·冲刺护符', item_level=1, requirements=u.UmbraPrimaryValues(),
        item_category=u.UmbraItemCategory.ACCESSORY, allowed_slots=[u.UmbraEquipmentSlot.AMULET],
        generation_profile=original.generation_profile, source_rarity=-1, affix_roll_configs=[],
        attribute_bonuses=[], damage_bonuses=[], primary_bonuses=u.UmbraPrimaryValues(), equipping_enabled=True))
    save(item)
    kit.append(item)
existing = list(state.initial_inventory_items)
# Resolve references by object path; Unreal exposes these soft references as loaded objects in this property.
for item in kit:
    if not any(str(ref) == str(item) or (hasattr(ref, 'get_path_name') and ref.get_path_name() == item.get_path_name()) for ref in existing):
        existing.append(item)
state.set_editor_property('initial_inventory_items', existing)
u.BlueprintEditorLibrary.compile_blueprint(bp)
save(bp)
sparrow = u.get_default_object(load('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
report = dict(animation_length=anim.get_play_length(), montage_length=montage.get_play_length(),
    dash_duration=dash.dash_duration, initial_count=len(state.initial_inventory_items), talismans=[a.get_path_name() for a in kit],
    sparrow_authored_timing=sparrow.survival_component.get_editor_property('use_authored_dash_timing'),
    sparrow_duration=sparrow.initial_skill_slots[7].definition.dash_duration)
(out / 'configuration.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('GREYSTONE_EVADE_CONFIGURED ' + str(report))
