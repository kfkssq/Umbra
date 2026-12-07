"""Manual, single-system review. No PIE, capture loop, asset saves or enemy changes."""
import unreal as u
import json
from pathlib import Path

root = '/Game/Asset/Fire_EXP_Vol01_Free/Niagara/Fire/Loop/'
names = ['NS_Sub_FireSmall_Loop_001', 'NS_Sub_FireMid_Loop_001',
         'NS_Sub_FireLarge_Loop_004', 'NS_Sub_FireTorch_Loop_002']
systems = [u.load_asset(root + n) for n in names]
assert all(systems)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not level.is_in_play_in_editor(), 'End PIE before opening review'
# Intended for a fresh editor launch: an empty unsaved world avoids running the
# full gallery or prototype behind the one Niagara asset being reviewed.
world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
u.SystemLibrary.execute_console_command(world, 't.MaxFPS 30')
asset_editor = u.get_editor_subsystem(u.AssetEditorSubsystem)

def show_free_fire(number):
    """Choose 1 Small / 2 Mid / 3 Large / 4 Torch; close previous review editors."""
    assert 1 <= number <= 4
    for asset in systems:
        asset_editor.close_all_editors_for_asset(asset)
    assert asset_editor.open_editor_for_assets([systems[number - 1]])
    u.EditorAssetLibrary.sync_browser_to_objects([root + n for n in names])
    return systems[number - 1].get_path_name()

selected = show_free_fire(1)
u.log('FREE_FIRE_MANUAL_REVIEW_READY: Small selected; 30 FPS cap; no recording')
out = Path(u.Paths.project_saved_dir()) / 'FreeFireReview'
out.mkdir(exist_ok=True)
(out / 'manual_review.json').write_text(json.dumps({
    'selected': selected, 'frame_cap': 30, 'capture_enabled': False,
    'requested_preview_asset': selected,
    'enemy_bindings_changed': False, 'saved_assets': False
}, indent=2), encoding='utf-8')
