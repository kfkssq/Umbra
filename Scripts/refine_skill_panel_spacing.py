"""Final authored spacing/contrast correction for the framed skill page."""
import unreal as u
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert 'CompactSkillPanels' not in ws, 'Legacy spacing pass does not apply to the compact functional layout'
hint=ws['NavigationHint'];hint.slot.set_position(u.Vector2D(92,127));hint.slot.set_size(u.Vector2D(860,32))
font=hint.font;font.size=20;hint.set_font(font)
for name,y in [('ZoomLabelFrame',127),('ZoomLabelFrameFill',127),('ZoomLabel',130),('UpgradeAvailability',840)]:
    w=ws[name];pos=w.slot.get_position();w.slot.set_position(u.Vector2D(pos.x,y))
if 'DetailsDivider' in ws:ws['DetailsDivider'].remove_from_parent()
for i in range(6):
    for k in range(1,6):ws[f'SkillNode_{i}_{k}Symbol'].set_color_and_opacity(u.SlateColor(specified_color=u.LinearColor(.84,.79,.66,1)))
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.SystemLibrary.quit_editor()
