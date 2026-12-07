"""Use the preserved Fab official screenshot for static identity UI only."""
import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState');assert bp
state=u.get_default_object(bp.generated_class())
props=['portrait_capture_class','full_body_preview_class','dynamic_portrait_material']
before={p:str(state.get_editor_property(p)) for p in props}
texture=u.load_asset('/Game/Characters/Rogue/UI/T_SparrowFabPortrait');assert texture
state.set_editor_property('character_portrait',texture)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
state=u.get_default_object(bp.generated_class())
assert state.character_portrait==texture
assert before=={p:str(state.get_editor_property(p)) for p in props}
out=Path(u.Paths.project_saved_dir())/'RogueStudioRepair';out.mkdir(exist_ok=True)
(out/'fab-static-portrait.json').write_text(json.dumps({'result':'passed','static_portrait':texture.get_path_name(),'dynamic_configuration_preserved':before},indent=2),encoding='utf8')
