"""Import originals with UE and export decoded PCM for reproducible audio preparation."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/OrbitAudio'
items=[('737748__squirrel_404__large-sword-swing.wav','Squirrel404LargeSword','SW_LargeSword_Original','sword'),('249418__midimagician__fire-burning-loop.wav','MidimagicianFire','SW_FireLoop_Original','fire'),('dragon-studio-fire-spell-impact-393921.mp3','DragonStudioFireSpellImpact','SW_FireImpact_Original','impact')]
for filename,pack,name,key in items:
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(out/'Source'/filename),destination_path='/Game/Asset/DownloadedAudio/'+pack,destination_name=name,automated=True,replace_existing=False,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 sound=u.load_asset('/Game/Asset/DownloadedAudio/'+pack+'/'+name);assert isinstance(sound,u.SoundWave),filename
 export=u.AssetExportTask();export.set_editor_properties(dict(object=sound,exporter=u.SoundExporterWAV(),filename=str(out/(key+'.wav')),automated=True,prompt=False,replace_identical=True))
 assert u.Exporter.run_asset_export_task(export),key
 u.log('ORBIT_ORIGINAL '+key+' '+str(sound.duration))
u.log('ORBIT_ORIGINALS_IMPORTED')
