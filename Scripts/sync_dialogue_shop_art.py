"""Sync serialized brushes from the latest shop, retaining the compact dialogue."""
import unreal as u
import runpy

def widgets(asset):
    return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(asset)}

bp=u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
dst=widgets(bp)
src=widgets(u.load_asset('/Game/UI/Shop/WBP_Shop'))
for target,source in [('MerchantPortrait','MerchantPortrait'),('PlayerPortrait','PlayerPortrait'),('DialoguePanelFrame','PlayerHeader')]:
    dst[target].set_brush(src[source].brush)
    dst[target].set_color_and_opacity(src[source].color_and_opacity)
for name,frame,y in [('MerchantPortrait','PortraitFrame',22),('PlayerPortrait','PlayerPortraitFrame',148)]:
    size=src[name].slot.get_size()
    width=84*size.x/size.y
    dst[name].slot.set_position(u.Vector2D(63-width/2,y))
    dst[name].slot.set_size(u.Vector2D(width,84))
    dst[frame].slot.set_position(u.Vector2D(55-width/2,y-8))
    dst[frame].slot.set_size(u.Vector2D(width+16,100))
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
runpy.run_path(u.Paths.project_dir()+'Scripts/smoke_compact_dialogue.py')
