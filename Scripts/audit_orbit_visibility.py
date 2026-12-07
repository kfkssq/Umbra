import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SwordStorm/VisibilityAudit';out.mkdir(exist_ok=True)
for p in ['/Game/Skills/Greystone/FX/P_OrbitSword_OnlyWind','/Game/ParagonGreystone/FX/Materials/Heroes/Greystone/Abilities/M_Greystone_Trail_OnlyWind']:
 a=u.load_asset(p);assert a
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/(a.get_name()+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));assert u.Exporter.run_asset_export_task(t)
