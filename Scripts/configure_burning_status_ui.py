"""Save burning status defaults and reuse the target panel's existing Buffs row in UE."""
import unreal as u
import runpy
from pathlib import Path

if not u.UmbraSkillEditorLibrary.configure_burning_status_ui():
    raise RuntimeError('Could not configure existing target panel status row')
runpy.run_path(str(Path(__file__).with_name('fix_burning_status_layout.py')))

panel = u.load_asset('/Game/UI/HUD/WBP_EnemyTargetPanel')
icon = u.load_asset('/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_fire')
if not panel or not icon:
    raise RuntimeError('Missing target panel or existing fire icon')
u.get_default_object(panel.generated_class()).set_editor_property('burning_icon', icon)
if not u.EditorAssetLibrary.save_loaded_asset(panel, False):
    raise RuntimeError('Could not save burning icon reference')

for name in ['SwordStorm', 'StoneRecovery', 'BattleFocus']:
    definition = u.load_asset('/Game/Skills/Greystone/DA_' + name)
    if not definition:
        raise RuntimeError('Missing skill definition: ' + name)
    definition.set_editor_property('burning_duration', 7.5)
    if not u.EditorAssetLibrary.save_loaded_asset(definition, False):
        raise RuntimeError('Could not save burning duration: ' + name)

u.log('BURNING_STATUS_UI_SAVED')
