"""One-time visual refinement of the newly authored service screens, preserving their trees."""
import unreal as u

for path in ['/Game/UI/Shop/WBP_Shop', '/Game/UI/Forge/WBP_WeaponUpgrade', '/Game/UI/Skills/WBP_SkillTree']:
    bp = u.load_asset(path)
    widgets = {w.get_name(): w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
    if 'ReferenceBLayout' in widgets or 'ReferenceALayout' in widgets:
        continue  # Approved reference B replaces the legacy three-column forge layout.
    for name in ['WindowFrame','PlayerInventoryFrame','MerchantInventoryFrame','TradeSummaryFrame',
                 'ForgeInventoryFrame','ForgeWorkbenchFrame','UpgradePreviewFrame','SkillTreePanelFrame','SkillDetailsFrame']:
        if name in widgets:
            brush = widgets[name].get_editor_property('brush')
            brush.set_editor_property('draw_as', u.SlateBrushDrawType.BOX)
            widgets[name].set_brush(brush)
            widgets[name].set_color_and_opacity(u.LinearColor(0.14,0.17,0.24,1))
    for name, text in [('PlayerGridNote','旅途珍藏与随身补给'),('MerchantGridNote','远道而来的珍稀货物')]:
        if name in widgets: widgets[name].set_text(text)
    if 'ForgeWeaponGrid' in widgets:
        for i in range(8):
            icon = ['daggers','axe','bow','firesword'][i % 4]
            widgets['ForgeWeaponGrid_%02dIcon' % (i + 1)].set_brush_from_texture(u.load_asset('/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_' + icon))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.SystemLibrary.quit_editor()
