"""Configure only the pointer presentation defaults on the production controller."""
import unreal as u
from pathlib import Path

texture = u.load_asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/Cursors/Cursor_Attack')
effect = u.load_asset('/Game/TopDown/Cursor/FX_Cursor_Success')
assert isinstance(texture, u.Texture2D)
assert isinstance(effect, u.NiagaraSystem)
bp = u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerController')
cdo = u.get_default_object(bp.generated_class())
cdo.set_editor_property('attack_cursor_texture', texture)
cdo.set_editor_property('attack_cursor_size', 40.0)
cdo.set_editor_property('move_click_effect', effect)
cdo.set_editor_property('move_click_effect_scale', 1.0)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
exec((Path(u.Paths.project_dir())/'Scripts/audit_pointer_assets.py').read_text(encoding='utf-8-sig'))
