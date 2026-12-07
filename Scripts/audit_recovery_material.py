import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryDissolve';out.mkdir(exist_ok=True)
m=u.load_asset('/Game/Asset/TeleportationFX/Material/M_Metal')
t=u.AssetExportTask();t.object=m;t.filename=str(out/'M_Metal.t3d');t.automated=True;t.prompt=False;t.replace_identical=True
u.log('EXPORT '+str(u.Exporter.run_asset_export_task(t)))
rows=[]
for p in [u.MaterialProperty.MP_BASE_COLOR,u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_OPACITY_MASK,u.MaterialProperty.MP_WORLD_POSITION_OFFSET]:
 try:
  n=u.MaterialEditingLibrary.get_material_property_input_node(m,p);rows.append([str(p),str(n)])
 except Exception as e:rows.append(str(e))
(out/'inputs.json').write_text(json.dumps(rows,indent=2))
