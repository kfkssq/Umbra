"""Apply the approved text-free XP strip and portrait level badge in Unreal Editor."""
import unreal as u
import json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ProgressionHUD';out.mkdir(exist_ok=True)
# Existing authored widgets: repair only the approved dimensions and overlay position.
hud=u.load_asset('/Game/UI/HUD/WBP_PlayerHUDGroup')
w={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(hud)}
w['SizeBox_31'].set_height_override(256)
w['PortraitAndLevel'].set_height_override(256)
w['PortraitAndLevel'].slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_BOTTOM)
w['SizeBox_33'].set_height_override(201.33)
w['Size_ExistingVitals'].set_height_override(84)
w['PlayerLevelBadge'].slot.set_position(u.Vector2D(103,228))
w['PlayerLevelBadge'].slot.set_size(u.Vector2D(50,32))
badge=u.load_asset('/Game/UI/HUD/WBP_PlayerLevelBadge')
bw={x.get_name():x for x in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(badge)}
bw['BadgeSize'].set_height_override(32)
for asset in [badge,hud]:
 u.BlueprintEditorLibrary.compile_blueprint(asset)
 assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
combat=u.load_asset('/Game/UI/HUD/WBP_CombatHUD')
group=next(w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(combat) if w.get_name()=='WBP_PlayerHUDGroup')
group.slot.set_anchors(u.Anchors(u.Vector2D(.5,1),u.Vector2D(.5,1)))
group.slot.set_alignment(u.Vector2D(0,0))
group.slot.set_position(u.Vector2D(-666,-260))
group.slot.set_auto_size(True)
u.BlueprintEditorLibrary.compile_blueprint(combat)
assert u.EditorAssetLibrary.save_loaded_asset(combat,False)
report={}
for name in ['WBP_PlayerHUDGroup','WBP_PlayerExperienceBar','WBP_PlayerLevelBadge']:
 bp=u.load_asset('/Game/UI/HUD/'+name)
 report[name]=u.UmbraSkillEditorLibrary.describe_widget(bp)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('PROGRESSION_HUD_CONFIGURED')
