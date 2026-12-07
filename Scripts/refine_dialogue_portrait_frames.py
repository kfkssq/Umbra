"""Copy the current shop portrait frame styling, preserving the dialogue layout."""
import unreal as u
import runpy

def widgets(bp):
    return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}

bp=u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
parts=widgets(bp)
shop=widgets(u.load_asset('/Game/UI/Shop/WBP_Shop'))
for target,source,y in [('PortraitFrame','MerchantPortraitFrame',14),('PlayerPortraitFrame','PartyPortraitFrame0',140)]:
    parts[target].set_brush(shop[source].brush)
    parts[target].set_color_and_opacity(shop[source].color_and_opacity)
    parts[target].slot.set_position(u.Vector2D(19,y))
    parts[target].slot.set_size(u.Vector2D(88,100))
    parts[target].slot.set_z_order(0)
for name in ['MerchantPortrait','PlayerPortrait']:
    parts[name].slot.set_z_order(1)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
runpy.run_path(u.Paths.project_dir()+'Scripts/smoke_compact_dialogue.py')
