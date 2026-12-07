"""Import approved derived artwork and update empty-slot maps through Unreal."""
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/SlotIconIntegration'
out.mkdir(exist_ok=True)
destination = '/Game/UI/CharacterMenu/EquipmentMenu/Textures'
textures = {}
for name in ['T_EmptyMainHand', 'T_EmptyOffHand', 'T_EmptyRelic']:
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(root / 'SourceArt/EquipmentSlots' / (name+'.png')), destination_path=destination, destination_name=name, automated=True, replace_existing=True, save=True))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = u.load_asset(destination+'/'+name)
    assert texture
    texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON, lod_group=u.TextureGroup.TEXTUREGROUP_UI, mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS, srgb=True))
    assert u.EditorAssetLibrary.save_loaded_asset(texture, False)
    textures[name] = texture
mapping = {getattr(u.UmbraEquipmentSlot, key): textures[name] for key, name in [('MAIN_HAND','T_EmptyMainHand'),('OFF_HAND','T_EmptyOffHand'),('AMULET','T_EmptyRelic'),('AMULET2','T_EmptyRelic'),('RING1','T_EmptyRelic'),('RING2','T_EmptyRelic')]}
rows = []
for path in ['/Game/UI/CharacterMenu/EquipmentMenu/WBP_EquipmentSlot', '/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment', '/Game/UI/Forge/WBP_ForgeEquipment']:
    bp = u.load_asset(path)
    assert bp
    objects = list(u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp))
    cdo = u.get_default_object(bp.generated_class())
    if isinstance(cdo, u.UmbraEquipmentSlotWidget): objects.append(cdo)
    slots = [w for w in objects if isinstance(w, u.UmbraEquipmentSlotWidget)]
    assert slots
    for w in slots:
        icons = dict(w.get_editor_property('empty_slot_icons'))
        icons.update(mapping)
        w.set_editor_property('empty_slot_icons', icons)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    for w in slots:
        assert all(w.get_editor_property('empty_slot_icons')[k] == v for k,v in mapping.items())
    rows.append(dict(asset=path, slots=len(slots)))
(out/'configuration.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
