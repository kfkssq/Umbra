"""Author only Greystone's character-page identity; never change the session player name."""
import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
assert bp
state=u.get_default_object(bp.generated_class())
before=str(state.get_editor_property('character_display_name'))
state.set_editor_property('character_display_name','Greystone')
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterIdentityCamera'
out.mkdir(exist_ok=True)
(out/'authoring.json').write_text(json.dumps({'result':'passed','asset':bp.get_path_name(),'before':before,'after':'Greystone'},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
