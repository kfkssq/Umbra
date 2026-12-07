"""UE 5.8 native import, PCM preparation and phase-specific RockSmash audio wiring."""
import array,datetime,hashlib,json,shutil,wave
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RockSmashAudio';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');assert d.leap_rock_smash
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash');assert d.strike_visual_class==bp.generated_class()
(out/'visual-blueprint.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_LeapSlam.uasset',backup/'DA_LeapSlam.uasset')
report=dict(delay=d.rock_crack_delay,crack_duration=d.rock_crack_duration,skill_volume=d.skill_sound_volume,backup=str(backup),sources=[])
def import_sound(source,folder,name):
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path=folder,destination_name=name,automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);sound=u.load_asset(folder+'/'+name);assert isinstance(sound,u.SoundWave)
 return sound
items=[('slam','dragon-studio-hard-heavy-impact-515256.mp3','DragonStudioHardHeavyImpact','HardHeavyImpact','strike_sound',2.),('crack','themediaguy-earthquake-rumble-amp-cracking-379298.mp3','TheMediaGuyEarthquake','EarthquakeCracking','rock_crack_sound',float(d.rock_crack_duration)),('burst','lordsonny-punch-a-rock-161647.mp3','LordSonnyPunchRock','PunchRock','rock_burst_sound',2.5)]
for key,filename,pack,title,prop,maximum in items:
 source=out/'Source'/filename;original=import_sound(source,'/Game/Asset/DownloadedAudio/'+pack,'SW_'+title+'_Original')
 decoded=out/(key+'-decoded.wav');export=u.AssetExportTask();export.set_editor_properties(dict(object=original,exporter=u.SoundExporterWAV(),filename=str(decoded),automated=True,prompt=False,replace_identical=True));assert u.Exporter.run_asset_export_task(export)
 with wave.open(str(decoded),'rb') as w:
  rate=w.getframerate();channels=w.getnchannels();assert w.getsampwidth()==2
  raw=array.array('h',w.readframes(w.getnframes()))
 samples=[sum(raw[i:i+channels])/channels for i in range(0,len(raw),channels)]
 n=min(len(samples),int(maximum*rate));step=max(1,int(.01*rate))
 if key=='crack':
  energy=[0.]
  for v in samples:energy.append(energy[-1]+v*v)
  start=max(range(0,len(samples)-n+1,step),key=lambda i:energy[i+n]-energy[i])
 else:
  # Remove leading silence only, keeping the original attack and pitch.
  threshold=max(abs(v) for v in samples)*.015
  start=max(0,next((i for i,v in enumerate(samples) if abs(v)>threshold),0)-int(.005*rate))
 samples=samples[start:start+n];fi=int(.003*rate);fo=int((.08 if key=='crack' else .06)*rate)
 samples=[int(v*min(1.,i/max(1,fi),(len(samples)-1-i)/max(1,fo))) for i,v in enumerate(samples)]
 name='SW_RockSmash_'+key.title();derived=out/(name+'.wav')
 with wave.open(str(derived),'wb') as w:w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(array.array('h',samples).tobytes())
 sound=import_sound(derived,'/Game/Skills/Greystone/Audio',name)
 sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD));assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
 old=d.get_editor_property(prop);d.set_editor_property(prop,sound)
 report['sources'].append(dict(key=key,filename=filename,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),original=original.get_path_name(),original_duration=original.duration,start=start/rate,duration=sound.duration,sound=sound.get_path_name(),previous=old.get_path_name() if old else None))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
report['concurrency']=str(d.skill_sound_concurrency.get_editor_property('concurrency')) if d.skill_sound_concurrency else None
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('ROCK_SMASH_AUDIO_CONFIGURED')
