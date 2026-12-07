"""Preview three top-frame choices in memory; never save the shop blueprint."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopHeavyOptions'
bp=u.load_asset('/Game/UI/Shop/WBP_Shop')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
options=[('A','/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/big_bar',.025),
('B','/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_stone',.055),
('C','/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_simple',.20)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=time.monotonic()
def tick(dt):
    if time.monotonic()-start<10:return
    try:
        for label,path,margin in options:
            for side in ['PlayerHeader','MerchantHeader']:
                w[side+'LeatherFill'].set_visibility(u.SlateVisibility.COLLAPSED)
                w[side+'SourceSize'].set_width_override(676)
                w[side+'SourceSize'].set_height_override(174)
                brush=w[side].get_editor_property('brush');brush.resource_object=u.load_asset(path)
                brush.draw_as=u.SlateBrushDrawType.BOX;brush.margin=u.Margin(margin,margin,margin,margin)
                w[side].set_brush(brush)
            u.BlueprintEditorLibrary.compile_blueprint(bp)
            assert u.UmbraSkillEditorLibrary.render_service_screen(bp,str(out/(label+'-shop.png')),u.Vector2D(1920,1080))
        (out/'options.json').write_text(json.dumps({'result':'passed','saved_assets':False,'options':options},indent=2),encoding='utf8')
    finally:
        u.unregister_slate_post_tick_callback(handle)
        u.EditorPythonScripting.set_keep_python_script_alive(False)
        u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
