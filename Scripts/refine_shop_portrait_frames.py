"""Match shop portrait art to the current dialogue, hiding unassigned party placeholders."""
import unreal as u,json
from pathlib import Path

def apply():
    bp=u.load_asset('/Game/UI/Shop/WBP_Shop')
    dialogue=u.load_asset('/Game/UI/Dialogue/WBP_MerchantDialogue')
    widgets=lambda b:{w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(b)}
    w=widgets(bp);d=widgets(dialogue)
    report={}
    for target,source in [('PartyPortraitFrame0','PlayerPortraitFrame'),('MerchantPortraitFrame','PortraitFrame')]:
        w[target].set_brush(d[source].brush)
        w[target].set_color_and_opacity(d[source].color_and_opacity)
        report[target]=str(d[source].brush.resource_object.get_path_name())
    # No companion roster exists yet; these Designer placeholders have no assigned character.
    for n in ['PartyPortraitFrame1Scale','PartyPortraitFrame2Scale']:
        w[n].set_visibility(u.SlateVisibility.COLLAPSED)
    assert u.UmbraSkillEditorLibrary.refine_shop_portrait_frames()
    (Path(u.Paths.project_saved_dir()).resolve()/'ShopHeavyFinal/portrait-frame.json').write_text(json.dumps(report,indent=2),encoding='utf8')

if __name__=='__main__':
    apply()
    u.SystemLibrary.quit_editor()

