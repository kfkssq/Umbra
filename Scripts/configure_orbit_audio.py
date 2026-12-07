"""UE 5.8: author three SwordStorm audio layers, preserving other skills."""
import array,datetime,hashlib,json,shutil,wave
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/OrbitAudio'
definition=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
for asset in [definition,library]:
 src=root/'Content'/(asset.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
report=dict(period=definition.orbit_period,duration=definition.orbit_duration,backup=str(backup),processing={})
def prepare(key,name,loop=False):
 with wave.open(str(out/(key+'.wav')),'rb') as w:
  rate=w.getframerate();channels=w.getnchannels();assert w.getsampwidth()==2
  raw=array.array('h',w.readframes(w.getnframes()))
 samples=[sum(raw[i:i+channels])/channels for i in range(0,len(raw),channels)]
 start=0;original=len(samples)/rate
 if key=='impact':
  # Start just before the strongest 10 ms attack; keep a short burst to limit overlapping tails.
  block=max(1,int(.01*rate));peak=max(range(0,len(samples)-block,block),key=lambda i:sum(x*x for x in samples[i:i+block]))
  start=max(0,peak-int(.03*rate));samples=samples[start:start+int(min(.65,definition.orbit_period*.8)*rate)]
 if key=='sword':samples=samples[:int(min(original,definition.orbit_period*.9)*rate)]
 if loop:
  # Overlap the source's end and beginning over 50 ms, preserving continuity at the loop seam.
  n=int(.05*rate);blend=[samples[-n+i]*(1-i/n)+samples[i]*(i/n) for i in range(n)]
  samples=samples[n:-n]+blend
 else:
  fade_in=int(.003*rate);fade_out=int((.04 if key=='impact' else .015)*rate)
  samples=[x*min(1.,i/max(1,fade_in),(len(samples)-1-i)/max(1,fade_out)) for i,x in enumerate(samples)]
 filename=out/(name+'.wav')
 with wave.open(str(filename),'wb') as w:
  w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(array.array('h',(int(max(-32768,min(32767,x))) for x in samples)).tobytes())
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(filename),destination_path='/Game/Skills/Greystone/Audio',destination_name=name,automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 sound=u.load_asset('/Game/Skills/Greystone/Audio/'+name);assert sound
 sound.set_editor_properties(dict(looping=loop,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
 if loop:sound.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
 assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
 report['processing'][key]=dict(source_duration=original,start=start/rate,duration=len(samples)/rate,sample_rate=rate,mono=True,loop=loop,sound=sound.get_path_name())
 return sound
sword=prepare('sword','SW_OrbitSword_Pass');fire=prepare('fire','SW_OrbitSword_FireLoop',True);impact=prepare('impact','SW_OrbitSword_FireImpact')
report['previous_pulse']=definition.sustain_pulse_sound.get_path_name() if definition.sustain_pulse_sound else None
definition.set_editor_properties(dict(sustain_pulse_sound=sword,orbit_loop_sound=fire,orbit_pass_volume=.3,orbit_loop_volume=.15))
rows=list(library.events);selected=[e for e in rows if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==definition.skill_id];assert len(selected)==1
entry=selected[0];report['previous_hit']=[s.get_path_name() for s in entry.sounds]
entry.set_editor_property('sounds',[impact]);library.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(definition,False)
assert u.EditorAssetLibrary.save_loaded_asset(library,False)
report.update(skill_volume=definition.skill_sound_volume,pass_gain=definition.skill_sound_volume*.3,fire_gain=definition.skill_sound_volume*.15,hit_volume=entry.volume,cooldown=entry.cooldown,global_cooldown=entry.global_cooldown)
report['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (out/'Source').iterdir()}
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('ORBIT_AUDIO_CONFIGURED')
# Preserve the latest approved mix when rebuilding the source-derived assets.
import runpy
runpy.run_path(str(root/'Scripts/configure_orbit_audio_mix.py'),run_name='__main__')
