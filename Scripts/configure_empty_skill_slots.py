"""Fill the two reserved HUD cells using the existing skill-slot presentation."""
import json
from pathlib import Path
import unreal as u

bar=u.load_asset('/Game/UI/Skills/WBP_SkillBar')
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bar)}
row=widgets['HorizontalBox_0']
source=widgets['SkillSlot_7']
assert row.get_children_count() in (8,10)
before=row.get_children_count()
for index in (8,9):
    name='SkillSlot_'+str(index)
    slot=widgets.get(name)
    if slot is None:
        slot=u.new_object(source.get_class(),outer=row.get_outer(),name=name)
        cell=row.add_child_to_horizontal_box(slot)
        for prop in ('padding','size','horizontal_alignment','vertical_alignment'):
            cell.set_editor_property(prop,source.slot.get_editor_property(prop))
    slot.set_editor_properties(dict(slot_index=index,preview_icon=None,preview_key_label='',preview_resource_cost=0.))
    slot.set_editor_property('frame_texture',source.get_editor_property('frame_texture'))
assert row.get_children_count()==10
assert u.UmbraSkillEditorLibrary.save_authored_widget(bar)
out=Path(u.Paths.project_saved_dir())/'EmptySkillSlots'
out.mkdir(exist_ok=True)
(out/'configure.json').write_text(json.dumps(dict(before=before,after=row.get_children_count(),added_slots=[8,9]),indent=2))
