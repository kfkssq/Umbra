"""Read-only export of existing heavy frame candidates for user review."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ShopHeavyOptions';out.mkdir(exist_ok=True)
paths={
'classic_info':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/info_window',
'classic_info2':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/info_window_2',
'classic_inventory':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/inventory_frame',
'classic_dialogue':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/dialoge_frame',
'classic_bottom':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/big_bar',
'fantasy_stone':'/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_stone',
'fantasy_simple':'/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_simple'}
for name,path in paths.items():
    obj=u.load_asset(path);assert obj,path
    task=u.AssetExportTask();task.object=obj;task.filename=str(out/(name+'.png'));task.automated=True;task.prompt=False;task.exporter=u.TextureExporterPNG()
    assert u.Exporter.run_asset_export_task(task)
u.SystemLibrary.quit_editor()
