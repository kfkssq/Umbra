import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RockCinematic';out.mkdir(exist_ok=True)
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(Path.home()/'Downloads/lordsonny-rock-cinematic-161648.mp3'),destination_path='/Game/Asset/DownloadedAudio/LordSonnyRockCinematic',destination_name='SW_RockCinematic_Original',automated=True,replace_existing=False,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound=u.load_asset('/Game/Asset/DownloadedAudio/LordSonnyRockCinematic/SW_RockCinematic_Original')
export=u.AssetExportTask();export.set_editor_properties(dict(object=sound,exporter=u.SoundExporterWAV(),filename=str(out/'original.wav'),automated=True,prompt=False,replace_identical=True));assert u.Exporter.run_asset_export_task(export)
