"""Keep the approach separate from the brightest arrival, which is anchored to Landed."""
import unreal as u,array,wave,json,datetime,shutil,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RecoveryDescentAudio'
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
with wave.open(str(out/'original.wav'),'rb') as w:
 rate=w.getframerate();ch=w.getnchannels();assert w.getsampwidth()==2
 raw=array.array('h',w.readframes(w.getnframes()))
analysis=json.loads((out/'spectrum.json').read_text());anchor=round(analysis['peak']['time']*rate)
# Omit the last 10ms from the lead so the brightest FFT window only appears at contact.
end=anchor-round(.01*rate);length=round(d.recovery_fall_duration*rate);first=max(0,end-length)
lead=array.array('h',raw[first*ch:end*ch])
# Quiet pre-peak texture covers the short physical-grounding interval after the authored fall.
grain=raw[(end-round(.06*rate))*ch:end*ch];hold=round(.25*rate)
for i in range(hold):
 for c in range(ch):lead.append(round(grain[(i*ch+c)%len(grain)]*.65))
def fade(samples,fade_in,fade_out):
 frames=len(samples)//ch
 for i in range(frames):
  gain=min(1.,i/max(1,round(fade_in*rate)),(frames-1-i)/max(1,round(fade_out*rate)))
  for c in range(ch):samples[i*ch+c]=round(samples[i*ch+c]*gain)
 return samples
# Crossfade the start of the appended hold, avoiding a hard amplitude jump.
join=(end-first);cross=round(.01*rate)
for i in range(cross):
 for c in range(ch):
  p=(join+i)*ch+c
  lead[p]=round(lead[p]*i/cross+raw[(end-cross+i)*ch+c]*(1-i/cross))
tail_end=len(raw)//ch
while tail_end>anchor+round(.2*rate) and max(abs(v) for v in raw[(tail_end-1)*ch:tail_end*ch])<32:tail_end-=1
tail=array.array('h',raw[anchor*ch:min(len(raw),(tail_end+round(.03*rate))*ch)])
report=dict(source='https://www.zapsplat.com/music/whoosh-approaching-white-noise-into-a-fast-pass/',author='Music For Video / Orlando Lanzini',license='ZapSplat Standard License, Basic; attribution required',credit='Sound effects obtained from https://www.zapsplat.com — Music For Video',sha256=hashlib.sha256((Path.home()/'Downloads/orlando_lanzini_whoosh_049.mp3').read_bytes()).hexdigest(),spectral_anchor=anchor/rate,centroid_hz=analysis['peak']['centroid'],lead_source_start=first/rate,lead_source_end=end/rate,hold_seconds=.25,segments=[],preserved={p:d.get_editor_property(p).get_path_name() if d.get_editor_property(p) else None for p in ['cast_sound','fall_sound','strike_sound','resolve_voice','recovery_landing_voice','recovery_launch_sound']})
for name,prop,samples,fi,fo in [('SW_Recovery_DescentWhoosh','recovery_descent_whoosh',lead,.03,.04),('SW_Recovery_DescentArrival','recovery_descent_arrival_sound',tail,.001,.05)]:
 file=out/(name+'.wav')
 with wave.open(str(file),'wb') as w:
  w.setparams((ch,2,rate,0,'NONE','not compressed'));w.writeframes(fade(samples,fi,fo).tobytes())
 t=u.AssetImportTask();t.set_editor_properties(dict(filename=str(file),destination_path='/Game/Skills/Greystone/Audio/Recovery',destination_name=name,automated=True,replace_existing=True,save=True));u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
 sound=u.load_asset('/Game/Skills/Greystone/Audio/Recovery/'+name)
 sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE));assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
 d.set_editor_property(prop,sound);report['segments'].append(dict(property=prop,path=sound.get_path_name(),duration=sound.duration))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('RECOVERY_DESCENT_CONFIGURED '+json.dumps(report))
