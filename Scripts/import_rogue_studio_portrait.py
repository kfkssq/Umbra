"""Import the visually reviewed PIE capture in a separate process (no Slate callback)."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueStudioRepair'
assert json.loads((out/'validation.json').read_text())['result']=='passed'
assert json.loads((out/'static-capture.json').read_text())['result']=='exported'
source=root/'SourceArt/Rogue/RogueStudioPortrait.png';assert source.is_file()
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path='/Game/Characters/Rogue/UI',destination_name='T_RogueStudioPortrait',automated=True,replace_existing=True,save=False))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
texture=u.load_asset('/Game/Characters/Rogue/UI/T_RogueStudioPortrait')
texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,compression_no_alpha=True,srgb=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS))
assert u.EditorAssetLibrary.save_loaded_asset(texture,False)
# Captured portraits are review artifacts. Static identity uses the user-selected Fab screenshot.
(out/'static-portrait.json').write_text(json.dumps({'result':'imported','image':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'texture':texture.get_path_name(),'mesh':'/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue','animation':'/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown'},indent=2),encoding='utf8')
