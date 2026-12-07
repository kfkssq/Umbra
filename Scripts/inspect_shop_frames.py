import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopGoldRow'
out.mkdir(exist_ok=True)
for name in ['fg4_borders_leather','fg4_borders_leather_bg','fg4_borders_01_14','fg4_borders_01_19','fg4_borders_01_26','fg4_borders_stone']:
    obj=u.load_asset('/Game/Asset/fantasy_gui_4/textures/borders/'+name)
    task=u.AssetExportTask();task.object=obj;task.filename=str(out/(name+'.png'));task.automated=True;task.prompt=False;task.exporter=u.TextureExporterPNG()
    assert u.Exporter.run_asset_export_task(task)
u.SystemLibrary.quit_editor()
