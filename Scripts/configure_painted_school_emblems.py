"""Narrow UE 5.8 migration; preserves cloth, school accents, widgets and gameplay."""
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/SchoolEmblemsPainted'
out.mkdir(parents=True, exist_ok=True)
source = root / 'SourceArt/SchoolEmblemsPainted'
styles = u.load_asset('/Game/UI/Skills/DA_SchoolBannerStyles')
assert styles
mapping = dict(styles.get_editor_property('schools'))
names = ['Fire', 'Cold', 'Lightning', 'Radiant', 'Poison', 'Shadow']
baseline = out / 'before.json'
if not baseline.exists():
    baseline.write_text(json.dumps({name: mapping[getattr(u.UmbraWeaponDamageType, name.upper())].export_text()
                                    for name in names}, indent=2), encoding='utf8')

if '-RestorePaintedEmblems' in u.SystemLibrary.get_command_line():
    for name, value in json.loads(baseline.read_text(encoding='utf8')).items():
        row = u.UmbraBannerStyle()
        row.import_text(value)
        mapping[getattr(u.UmbraWeaponDamageType, name.upper())] = row
else:
    assets = u.AssetToolsHelpers.get_asset_tools()
    for name in names:
        path = source / ('T_Emblem_' + name + '.png')
        assert path.is_file(), path
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(path), destination_path='/Game/UI/SchoolEmblemsPainted',
            destination_name='T_Emblem_' + name, automated=True, replace_existing=True, save=False))
        assets.import_asset_tasks([task])
        texture = u.load_asset('/Game/UI/SchoolEmblemsPainted/T_Emblem_' + name)
        assert isinstance(texture, u.Texture2D)
        texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
            srgb=True, lod_group=u.TextureGroup.TEXTUREGROUP_UI,
            power_of_two_mode=u.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION,
            resize_during_build_x=512, resize_during_build_y=512,
            mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, never_stream=True,
            filter=u.TextureFilter.TF_TRILINEAR, address_x=u.TextureAddress.TA_CLAMP,
            address_y=u.TextureAddress.TA_CLAMP))
        assert u.EditorAssetLibrary.save_loaded_asset(texture, False)
        key = getattr(u.UmbraWeaponDamageType, name.upper())
        row = mapping[key]
        row.set_editor_properties(dict(emblem=texture, use_original_emblem_colors=True,
            emblem_opacity=1., emblem_size=u.Vector2D(240, 240)))
        mapping[key] = row

styles.set_editor_property('schools', mapping)
assert u.EditorAssetLibrary.save_loaded_asset(styles, False)
report = {name: mapping[getattr(u.UmbraWeaponDamageType, name.upper())].export_text() for name in names}
(out / 'configured.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('PAINTED_EMBLEMS_CONFIGURED')
