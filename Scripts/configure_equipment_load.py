"""Import attributed weight icon and append the editable equipment load footer."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();source=root/'SourceAssets/GameIconsDelapouite/weight.png'
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path='/Game/Asset/GameIconsDelapouite',destination_name='T_Weight',automated=True,save=True,replace_existing=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
icon=u.load_asset('/Game/Asset/GameIconsDelapouite/T_Weight');assert icon
icon.set_editor_properties(dict(lod_group=u.TextureGroup.TEXTUREGROUP_UI,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,srgb=True))
assert u.EditorAssetLibrary.save_loaded_asset(icon,False)
assert u.UmbraSkillEditorLibrary.add_equipment_load_ui()
(root/'Docs/EquipmentLoadIconSource.json').write_text(json.dumps(dict(author='Delapouite',source='https://game-icons.net/1x1/delapouite/weight.html',
    download='https://game-icons.net/icons/ffffff/transparent/1x1/delapouite/weight.png',license='CC BY 3.0',license_url='https://creativecommons.org/licenses/by/3.0/',
    attribution='Weight icon by Delapouite, game-icons.net, licensed under CC BY 3.0.',modifications='None; original white transparent PNG imported as UI texture.',
    sha256=hashlib.sha256(source.read_bytes()).hexdigest(),asset='/Game/Asset/GameIconsDelapouite/T_Weight'),indent=2),encoding='utf8')
u.log('EQUIPMENT_LOAD_UI_SAVED')
