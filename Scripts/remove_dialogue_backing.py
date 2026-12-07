"""Apply the dialogue backing fix through the editor, then run layout and PIE checks."""
import unreal as u
import runpy

bp = u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
widgets['DialoguePanelFill'].set_visibility(u.SlateVisibility.COLLAPSED)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
runpy.run_path(u.Paths.project_dir()+'Scripts/smoke_compact_dialogue.py')
