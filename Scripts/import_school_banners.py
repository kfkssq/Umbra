"""Import approved, unmodified banners and author an editable placeholder selector."""
import unreal as u
import json, hashlib, shutil, datetime
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/SchoolBanners'
out.mkdir(parents=True, exist_ok=True)
names = ['Fire', 'Radiant', 'Turquoise', 'Poison', 'Lightning', 'Shadow', 'Cold']
destination = '/Game/Asset/SchoolBanners'
report = {'license': 'User supplied; original author and redistribution license unverified', 'banners': []}
textures = []
for name in names:
    source = root / 'SourceAssets/SchoolBanners' / (name + '.png')
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(source), destination_path=destination,
        destination_name='T_Banner_' + name, automated=True, replace_existing=False, save=False))
    path = destination + '/T_Banner_' + name
    if not u.EditorAssetLibrary.does_asset_exist(path):
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = u.load_asset(path)
    assert isinstance(texture, u.Texture2D)
    texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
        lod_group=u.TextureGroup.TEXTUREGROUP_UI, mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        srgb=True, never_stream=True))
    assert u.EditorAssetLibrary.save_loaded_asset(texture, False)
    textures.append(texture)
    report['banners'].append(dict(index=len(textures)-1, name=name, source=str(source.relative_to(root)),
        sha256=hashlib.sha256(source.read_bytes()).hexdigest(), asset=path))

bp = u.load_asset('/Game/UI/Skills/WBP_SkillTree')
shutil.copy2(root/'Content/UI/Skills/WBP_SkillTree.uasset', out/('before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
left = widgets['LeftColumn']
tree = left.get_outer()
switcher = widgets.get('SchoolBannerSwitcher')
if switcher is None:
    switcher = u.new_object(u.WidgetSwitcher, outer=tree, name='SchoolBannerSwitcher')
    slot = left.add_child_to_canvas(switcher)
    slot.set_anchors(u.Anchors(u.Vector2D(.5, 0), u.Vector2D(.5, 0)))
    slot.set_alignment(u.Vector2D(.5, 0))
    slot.set_position(u.Vector2D(0, 380))
    slot.set_size(u.Vector2D(170, 380))
    for name, texture in zip(names, textures):
        overlay = u.new_object(u.Overlay, outer=tree, name='SchoolBannerPage_' + name)
        switcher.add_child(overlay)
        scale = u.new_object(u.ScaleBox, outer=tree, name='SchoolBannerFit_' + name)
        scale.set_stretch(u.Stretch.SCALE_TO_FIT)
        slot = overlay.add_child_to_overlay(scale)
        slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_FILL)
        slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
        image = u.new_object(u.Image, outer=tree, name='SchoolBanner_' + name)
        image.set_brush_from_texture(texture, True)
        scale.add_child(image)
switcher.set_active_widget_index(0)
assert switcher.get_children_count() == 7
current = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for name, texture in zip(names, textures):
    assert current['SchoolBanner_' + name].brush.resource_object == texture
    assert current['SchoolBannerFit_' + name].stretch == u.Stretch.SCALE_TO_FIT
assert len([w for w in current.values() if isinstance(w, u.UmbraSkillTreeNode)]) == 42
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
report['result'] = 'saved'
report['placeholder_only'] = True
report['mapping_status'] = 'Provisional names only; white/red-edge banner is not approved as the final Radiant style. No gameplay school binding.'
(out/'import.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
(root/'Docs/SchoolBannerSources.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
assert u.UmbraSkillEditorLibrary.render_service_screen(bp, str(out/'preview.png'), u.Vector2D(1695,900))
u.SystemLibrary.quit_editor()

