"""Center the full plate on the parchment, with slightly darker ink."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'AntiqueMagicCircleCentered';out.mkdir(exist_ok=True)
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
rune=ws['AntiqueRuneCircle'];middle=ws['MiddleColumn'];paper=ws['ParchmentSkillPages']
rune.remove_from_parent();middle.add_child(rune)
# Parchment fills Body - 170; its center is 85 units above the full column center.
s=rune.slot;s.set_anchors(u.Anchors(u.Vector2D(.5,.5),u.Vector2D(.5,.5)))
s.set_alignment(u.Vector2D(.5,.5));s.set_position(u.Vector2D(0,-85))
s.set_size(u.Vector2D(480*1280/1316,480));s.set_z_order(paper.slot.get_z_order()+1)
ws['TreeViewport'].slot.set_z_order(s.get_z_order()+1)
rune.set_color_and_opacity(u.LinearColor(.065,.035,.015,.38))
rune.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
(out/'assets.json').write_text(json.dumps({'result':'passed','parent':'MiddleColumn','anchor':[.5,.5],'alignment':[.5,.5],'offset':[0,-85],'parchment_bottom_strip':170,'color':[.065,.035,.015,.38],'full_plate':True},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
