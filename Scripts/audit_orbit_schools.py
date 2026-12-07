import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitSchools';out.mkdir(exist_ok=True)
r={}
for name in ['Electric','Ice','Mystic','Water','Dark']:
 a=u.load_asset('/Game/Asset/SlashTrailElemental/Niagara/Sword/NS_Sword_'+name)
 r[name]=u.UmbraSkillEditorLibrary.filter_wave_emitters(a,[])+'\n'+u.UmbraSkillEditorLibrary.audit_niagara_colors(a)
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/(name+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));u.Exporter.run_asset_export_task(t)
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
