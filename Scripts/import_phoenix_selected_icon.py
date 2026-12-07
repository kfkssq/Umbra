"""Import the user-selected Phoenix Dive silhouette and synchronize its UI references."""
import unreal as u
import json, hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/PhoenixIcon';out.mkdir(exist_ok=True)
source=root/'SourceArt/GreystoneSkill56Stencil/05_PhoenixDive_Selected.png'
definition=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
slots=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class()).initial_skill_slots
assert slots[4].definition==definition and str(definition.display_name)=='凤凰俯冲'
old=definition.icon
task=u.AssetImportTask()
task.set_editor_properties(dict(filename=str(source),destination_path='/Game/UI/Icons/Greystone',destination_name='T_PhoenixDive_Selected',automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
icon=u.load_asset('/Game/UI/Icons/Greystone/T_PhoenixDive_Selected')
assert isinstance(icon,u.Texture2D)
icon.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,lod_group=u.TextureGroup.TEXTUREGROUP_UI,srgb=True))
assert u.EditorAssetLibrary.save_loaded_asset(icon,False)
definition.set_editor_property('icon',icon)
assert u.EditorAssetLibrary.save_loaded_asset(definition,False)
changed=[]
for path in ['/Game/UI/Skills/WBP_SkillBar','/Game/UI/Skills/WBP_SkillTree']:
 bp=u.load_asset(path);names=[]
 for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
  if isinstance(w,u.UmbraSkillSlotWidget) and w.slot_index==4:
   w.set_editor_property('preview_icon',icon);names.append(w.get_name())
  elif isinstance(w,u.Image) and w.get_editor_property('brush').get_editor_property('resource_object')==old:
   w.set_brush_from_texture(icon,False);names.append(w.get_name())
 if names:
  assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
  changed.append(dict(asset=path,widgets=names))
report=dict(source=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),before=old.get_path_name(),after=icon.get_path_name(),changed=changed)
(out/'import.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
