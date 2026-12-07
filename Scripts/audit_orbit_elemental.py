import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'OrbitElemental';out.mkdir(exist_ok=True)
base='/Game/Asset/SlashTrailElemental/'
for rel in ['Niagara/Sword/NS_Sword_Fire','Niagara/SlashTrail/NS_SlashTrail_Fire','Material/M_Weapon_Fire','Material/M_SlashTrail_Fire']:
 a=u.load_asset(base+rel);assert a
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/(a.get_name()+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));u.Exporter.run_asset_export_task(t)
 if isinstance(a,u.NiagaraSystem):
  (out/(a.get_name()+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(a,[]),encoding='utf-8')
