"""One-time visual refinement: fill skill-node buttons with their existing icons."""
import unreal as u
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
nodes=[w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp) if isinstance(w,u.UmbraSkillTreeNode) and w.node_kind==0]
assert len(nodes)==12
for node in nodes:
    slot=node.get_content().slot
    slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_FILL)
    slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_FILL)
    slot.set_padding(u.Margin(2,2,2,2))
definitions=[next(n.definition for n in nodes if n.skill_index==i) for i in range(6)]
assert u.UmbraSkillEditorLibrary.migrate_six_skill_tree(definitions)
u.SystemLibrary.quit_editor()
