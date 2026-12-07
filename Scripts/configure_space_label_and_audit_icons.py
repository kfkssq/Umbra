import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneSilhouetteV3'
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState');cdo=u.get_default_object(bp.generated_class());slots=list(cdo.initial_skill_slots)
assert slots[7].definition.execution==u.UmbraSkillExecution.BLINK_DASH
slots[7].set_editor_property('key_label','space');cdo.set_editor_property('initial_skill_slots',slots)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
bar=u.load_asset('/Game/UI/Skills/WBP_SkillBar')
for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bar):
 if isinstance(w,u.UmbraSkillSlotWidget) and w.slot_index==7:w.set_editor_property('preview_key_label','space')
assert u.UmbraSkillEditorLibrary.save_authored_widget(bar)
rows=[]
for i,s in enumerate(slots[:6]):
 d=s.definition
 rows.append(dict(index=i,name=str(d.display_name),definition=d.get_path_name(),icon=d.icon.get_path_name(),description=str(d.description)))
 t=u.AssetExportTask();t.set_editor_properties(dict(object=d.icon,filename=str(out/('original-'+str(i+1)+'.png')),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterPNG()));assert u.Exporter.run_asset_export_task(t)
(out/'audit.json').write_text(json.dumps(dict(key=str(slots[7].key_label),skills=rows),ensure_ascii=False,indent=2),encoding='utf8')
