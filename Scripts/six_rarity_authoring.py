"""Six-quality migration helpers. Only quality fields are owned by this module."""
import json, re
import unreal as u

VERSION = 1004
NAMES = ('COMMON', 'MAGIC', 'RARE', 'EPIC', 'LEGENDARY', 'UNIQUE')
COUNTS = (1, 2, 3, 4, 4, 4)
WEIGHTS = (50., 30., 15., 5., 1., 1.)

def source_rank(item):
    lib = u.EditorAssetLibrary
    identity = str(item.definition_id)
    if identity.startswith('SchoolPilot.') or identity.startswith('BalanceV1.DA_Item_SchoolPilot_'):
        return -1, 'SchoolPilot authored prototype: explicit UnclassifiedRarities policy'
    raw = lib.get_metadata_tag(item, 'UmbraItemImport.Source')
    if raw:
        source = json.loads(raw)
        source = source.get('item', source)
        if 'source_rarity' in source:
            return int(source['source_rarity']), 'UmbraItemImport.Source/source_rarity'
        return int(source['raw_params']['rarity']), 'UmbraItemImport.Source/raw_params/rarity'
    recipe = lib.get_metadata_tag(item, 'UmbraRandomEquipment.Recipe')
    if recipe:
        draft = u.load_asset(json.loads(recipe)['source'])
        assert draft, item.get_path_name()
        value, origin = source_rank(draft)
        return value, draft.get_path_name() + ':' + origin
    # Balance's hand clones do not retain package metadata. Resolve their stable
    # imported table/row identity back to the original V2 definition, then read provenance.
    key = re.search(r'ER_EquipParam(?:Weapon|Protector)_\d+', identity)
    if key and identity.startswith('BalanceV1.'):
        original = u.load_asset('/Game/Items/GeneratedEquipment/V2/Items/DA_Item_' + key.group(0))
        assert original and str(original.definition_id) == 'RandomV2.' + key.group(0), identity
        value, origin = source_rank(original)
        return value, original.get_path_name() + ':' + origin
    # Project-authored prototypes deliberately retain unknown provenance.
    assert not any(x in str(item.definition_id) for x in ('ER_EquipParam', 'NativeV1.')), item.get_path_name()
    return -1, 'Project-authored: explicit UnclassifiedRarities policy'

def configure_profile(profile):
    art = u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Generation_Material')
    existing = {r.rarity: r for r in profile.rarities}
    fallback = {r.rarity: r for r in art.rarities}
    rows = []
    for name, count, weight in zip(NAMES, COUNTS, WEIGHTS):
        quality = getattr(u.UmbraItemRarity, name)
        row = existing[quality] if quality in existing else fallback[quality]
        row.set_editor_property('affix_count', count)
        row.set_editor_property('weight', weight)
        rows.append(row)
    profile.set_editor_property('rarities', rows)
    profile.set_editor_property('use_source_rarity_rules', True)
    profile.set_editor_property('rarity_from_affix_count', False)
    profile.set_editor_property('source_two_legendary_chance', .25)
    profile.set_editor_property('unclassified_rarities', [getattr(u.UmbraItemRarity, n) for n in NAMES[:4]])
    profile.set_editor_property('rules_version', VERSION)
