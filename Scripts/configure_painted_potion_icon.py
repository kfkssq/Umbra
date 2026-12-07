"""Import the painted potion icon; only change its definition and slot preview."""
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
destination = '/Game/UI/Icons/Potions'
asset_path = destination + '/T_HealthPotion_Painted'
definition = u.load_asset('/Game/Skills/Survival/DA_HealingPotion')
assert definition
old_icon = definition.icon.get_path_name()
task = u.AssetImportTask()
task.set_editor_properties(dict(
    filename=str(root / 'SourceArt/UI/Potions/health-potion-painted-v1.png'),
    destination_path=destination, destination_name='T_HealthPotion_Painted',
    automated=True, replace_existing=True, save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
icon = u.load_asset(asset_path)
assert isinstance(icon, u.Texture2D)
icon.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_EDITOR_ICON)
icon.set_editor_property('lod_group', u.TextureGroup.TEXTUREGROUP_UI)
icon.set_editor_property('srgb', True)
assert u.EditorAssetLibrary.save_loaded_asset(icon, False)
definition.set_editor_property('icon', icon)
assert u.EditorAssetLibrary.save_loaded_asset(definition, False)
bar = u.load_asset('/Game/UI/Skills/WBP_SkillBar')
changed = []
for widget in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bar):
    if isinstance(widget, u.UmbraSkillSlotWidget) and widget.slot_index == 6:
        widget.set_editor_property('preview_icon', icon)
        changed.append(widget.get_name())
assert changed, 'Potion preview slot not found'
assert u.UmbraSkillEditorLibrary.save_authored_widget(bar)
report = dict(before=old_icon, after=definition.icon.get_path_name(), preview_widgets=changed)
(root / 'Saved/PotionIcon/import.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
u.log('PAINTED_POTION_ICON_SAVED ' + json.dumps(report))
