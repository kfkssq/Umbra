"""Read-only exports used to calibrate the approved explosion's main sprite."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ExplosionChainReview'
out.mkdir(exist_ok=True)
for path, name, exporter in [
    ('/Game/Asset/Fire_EXP_Vol01_Free/Texture/EXP/T_Sub_EXP_Large_001_01','flipbook.png',u.TextureExporterPNG()),
    ('/Game/Asset/Fire_EXP_Vol01_Free/Material/M_Sub_EXPMaster','material.t3d',u.ObjectExporterT3D()),
    ('/Game/Asset/Fire_EXP_Vol01_Free/MI/EXP/MI_Sub_EXP_Large_001_01','instance.t3d',u.ObjectExporterT3D())]:
    asset=u.load_asset(path); assert asset
    task=u.AssetExportTask()
    task.set_editor_properties(dict(object=asset,filename=str(out/name),automated=True,prompt=False,replace_identical=True,exporter=exporter))
    assert u.Exporter.run_asset_export_task(task)
u.SystemLibrary.quit_editor()
