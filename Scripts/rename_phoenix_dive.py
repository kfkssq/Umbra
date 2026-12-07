"""Rename Greystone slot five; preserve slot six and all gameplay/visual tuning."""
import json
from pathlib import Path
import unreal as u

bp = u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
slots = list(u.get_default_object(bp.generated_class()).initial_skill_slots)
assert len(slots) >= 6
definition = slots[4].definition
assert definition == u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
before = str(definition.display_name)
six_before = str(slots[5].definition.display_name)
definition.set_editor_property('display_name', '凤凰俯冲')
assert u.EditorAssetLibrary.save_loaded_asset(definition, False)
assert str(definition.display_name) == '凤凰俯冲'
# Some Designer-authored node labels are cached text, even when their Definition reference is unchanged.
# Change only the old display-name tokens; preserve layout, brushes, numeric rich text and all other text.
labels=[]
for path in u.EditorAssetLibrary.list_assets('/Game/UI', True, False):
    if not path.rsplit('/',1)[-1].startswith('WBP_'):continue
    widget_bp=u.load_asset(path)
    if not isinstance(widget_bp,u.WidgetBlueprint):continue
    changed=[]
    for widget in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(widget_bp):
        if not isinstance(widget,(u.TextBlock,u.RichTextBlock)):continue
        old=str(widget.get_text());new=old
        for token in ['石化复苏','高空复苏']:
            new=new.replace(token,'凤凰俯冲')
        if old!=new:
            widget.set_text(new)
            changed.append(dict(widget=widget.get_name(),before=old,after=new))
    if changed:
        assert u.UmbraSkillEditorLibrary.save_authored_widget(widget_bp),path
        labels.append(dict(asset=path,labels=changed))
assert str(slots[5].definition.display_name)==six_before=='战意'
out = Path(u.Paths.project_saved_dir()) / 'GreystoneIconsV2'
out.mkdir(parents=True, exist_ok=True)
(out / 'rename.json').write_text(json.dumps({
    'asset': definition.get_path_name(), 'before': before, 'after': str(definition.display_name),
    'skills': [{'name': str(s.definition.display_name), 'asset': s.definition.get_path_name()}
               for s in slots[:6]], 'changed_properties': ['DisplayName'],
    'cached_widget_labels':labels,'slot_six_unchanged':True
}, ensure_ascii=False, indent=2), encoding='utf-8')
u.log('PHOENIX_DIVE_RENAME_SAVED')
