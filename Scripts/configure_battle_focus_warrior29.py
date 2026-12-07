"""Set only Battle Focus icon and its authored UI previews."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SkillMatte';out.mkdir(exist_ok=True)
definition=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
icon=u.load_asset('/Game/Asset/Icons/flat_skills_icons_no_color/warrior/warrior_29')
assert definition and isinstance(icon,u.Texture2D)
old=definition.icon
definition.set_editor_property('icon',icon)
assert u.EditorAssetLibrary.save_loaded_asset(definition,False)
changed=[]
for path in ['/Game/UI/Skills/WBP_SkillBar','/Game/UI/Skills/WBP_SkillTree']:
 bp=u.load_asset(path);names=[]
 for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
  if isinstance(w,u.UmbraSkillSlotWidget) and w.slot_index==5:
   w.set_editor_property('preview_icon',icon);names.append(w.get_name())
  elif isinstance(w,u.Image) and w.get_editor_property('brush').get_editor_property('resource_object')==old:
   w.set_brush_from_texture(icon,False);names.append(w.get_name())
 if names:
  assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
  changed.append(dict(asset=path,widgets=names))
(out/'configure.json').write_text(json.dumps(dict(before=old.get_path_name(),after=icon.get_path_name(),changed=changed),indent=2))
