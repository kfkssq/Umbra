import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitPoisonWater';out.mkdir(exist_ok=True)
report={}
for name in ['NS_SlashTrail_Water','NS_Sword_Water']:
 folder='SlashTrail' if 'SlashTrail' in name else 'Sword'
 a=u.load_asset('/Game/Asset/SlashTrailElemental/Niagara/'+folder+'/'+name)
 report[name]=u.UmbraSkillEditorLibrary.filter_wave_emitters(a,[])
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/(name+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));u.Exporter.run_asset_export_task(t)
for name in ['MI_Weapon_Water','MI_Water_1','MI_Water_2','M_Water']:
 a=u.load_asset('/Game/Asset/SlashTrailElemental/Material/'+name)
 report[name]={str(n):str(u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(a,n)) if isinstance(a,u.MaterialInstanceConstant) else str(u.MaterialEditingLibrary.get_material_default_vector_parameter_value(a,n)) for n in u.MaterialEditingLibrary.get_vector_parameter_names(a)}
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
