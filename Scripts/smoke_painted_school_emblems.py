"""Reload saved styles and exercise existing banner PIE smoke with painted-color assertions."""
from pathlib import Path
import json
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/SchoolEmblemsPainted'
out.mkdir(parents=True, exist_ok=True)
styles = u.load_asset('/Game/UI/Skills/DA_SchoolBannerStyles')
assert styles
baseline = json.loads((out / 'before.json').read_text(encoding='utf8'))
checks = []
for name, original in baseline.items():
    key = getattr(u.UmbraWeaponDamageType, name.upper())
    row = styles.schools[key]
    old = u.UmbraBannerStyle()
    old.import_text(original)
    for prop in ['cloth_tint', 'tint_strength', 'cloth_brightness', 'cloth_contrast', 'emblem_color', 'emblem_offset']:
        assert row.get_editor_property(prop) == old.get_editor_property(prop), (name, prop)
    assert row.use_original_emblem_colors and row.emblem_opacity == 1.
    assert row.emblem.get_path_name() == '/Game/UI/SchoolEmblemsPainted/T_Emblem_' + name + '.T_Emblem_' + name
    assert row.emblem.srgb and row.emblem.never_stream
    assert row.emblem.lod_group == u.TextureGroup.TEXTUREGROUP_UI
    assert row.emblem.mip_gen_settings == u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE
    assert row.emblem.filter == u.TextureFilter.TF_TRILINEAR
    assert row.emblem.resize_during_build_x == row.emblem.resize_during_build_y == 512
    checks.append(name + ': saved painted texture, original palette, unchanged cloth/accent/offset')
(out / 'readback.json').write_text(json.dumps(dict(result='passed', checks=checks), indent=2), encoding='utf8')

# Reuse the established real equipment/skill/MID/neutral smoke; never rerun the old initializer.
code = (root / 'Scripts/smoke_dynamic_school_banner.py').read_text(encoding='utf-8-sig')
code = code.replace("/'SchoolBannerDynamic'", "/'SchoolEmblemsPainted'")
needle = "state['checks'].append(names[index]+': synchronous equip event; MID reused')"
replacement = """image = lib.find_presentation_widget(banner,'EmblemImage')
            assert image.get_editor_property('color_and_opacity') == u.LinearColor(1,1,1,1)
            assert image.get_editor_property('brush').resource_object == styles.schools[actual.element].emblem
            assert image.get_render_opacity() == 1.
            state['checks'].append(names[index]+': painted original color and correct texture; synchronous equip event; MID reused')"""
assert needle in code
code = code.replace(needle, replacement)
exec(compile(code, str(root / 'Scripts/smoke_dynamic_school_banner.py'), 'exec'), globals())
