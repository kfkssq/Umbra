import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryDescentAudio';out.mkdir(exist_ok=True)
t=u.AssetImportTask();t.set_editor_properties(dict(filename=str(Path.home()/'Downloads/orlando_lanzini_whoosh_049.mp3'),destination_path='/Game/Asset/DownloadedAudio/MusicForVideoWhoosh',destination_name='SW_ApproachingWhoosh_Original',automated=True,replace_existing=True,save=True));u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
s=u.load_asset('/Game/Asset/DownloadedAudio/MusicForVideoWhoosh/SW_ApproachingWhoosh_Original')
e=u.AssetExportTask();e.set_editor_properties(dict(object=s,exporter=u.SoundExporterWAV(),filename=str(out/'original.wav'),automated=True,prompt=False,replace_identical=True));assert u.Exporter.run_asset_export_task(e)
