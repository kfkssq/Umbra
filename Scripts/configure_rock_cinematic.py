"""Split cinematic buildup from its final dominant impact; anchor impact to actual Landed."""
import unreal as u,array,wave,math,json,datetime,shutil,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RockCinematic'
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',backup/'DA_StoneRecovery.uasset')
with wave.open(str(out/'original.wav'),'rb') as w:
 rate=w.getframerate();ch=w.getnchannels();assert w.getsampwidth()==2
 raw=array.array('h',w.readframes(w.getnframes()))
# Anchor at the strongest 20ms energy window (the final dominant boom), not the file start.
hop=int(rate*.02);energy=[sum(v*v for v in raw[i*ch:(i+hop)*ch]) for i in range(0,len(raw)//ch,hop)]
anchor=max(range(len(energy)),key=energy.__getitem__)*hop
lead_frames=round(d.recovery_fall_duration*rate);start=max(0,anchor-lead_frames)
report=dict(anchor_seconds=anchor/rate,lead_source_start=start/rate,fall_seconds=d.recovery_fall_duration,source='https://pixabay.com/sound-effects/film-special-effects-rock-cinematic-161648/',license='Pixabay Content License',author='LordSonny',sha256=hashlib.sha256((Path.home()/'Downloads/lordsonny-rock-cinematic-161648.mp3').read_bytes()).hexdigest(),previous={p:d.get_editor_property(p).get_path_name() if d.get_editor_property(p) else None for p in ['fall_sound','strike_sound']},segments=[])
for name,prop,first,last in [('SW_Recovery_RockCinematic_Lead','fall_sound',start,anchor),('SW_Recovery_RockCinematic_Land','strike_sound',anchor,len(raw)//ch)]:
 samples=array.array('h',raw[first*ch:last*ch]);frames=len(samples)//ch
 fade_in=round(rate*(.015 if prop=='fall_sound' else .002));fade_out=round(rate*(.025 if prop=='fall_sound' else .06))
 for i in range(frames):
  gain=min(1.,i/max(1,fade_in),(frames-1-i)/max(1,fade_out))
  for c in range(ch):samples[i*ch+c]=round(samples[i*ch+c]*gain)
 file=out/(name+'.wav')
 with wave.open(str(file),'wb') as w:w.setparams((ch,2,rate,0,'NONE','not compressed'));w.writeframes(samples.tobytes())
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(file),destination_path='/Game/Skills/Greystone/Audio/Recovery',destination_name=name,automated=True,replace_existing=True,save=True));u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 sound=u.load_asset('/Game/Skills/Greystone/Audio/Recovery/'+name);sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE));assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
 d.set_editor_property(prop,sound);report['segments'].append(dict(name=name,property=prop,duration=sound.duration))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('ROCK_CINEMATIC_CONFIGURED')
