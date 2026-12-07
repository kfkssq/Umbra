"""UE 5.8: Sword Contact (CC0), only the BreachSlash SkillHit audio-library row."""
import datetime, hashlib, json, math, shutil, struct, wave
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SwordContact'
source=out/'Source/591155__ultraaxvii__sword-contact-with-swipe.wav'
data=source.read_bytes();assert data[:4]==b'RIFF' and data[8:12]==b'WAVE'
chunks={};offset=12
while offset+8<=len(data):
 name,size=struct.unpack_from('<4sI',data,offset);chunks[name]=data[offset+8:offset+8+size];offset+=8+size+size%2
tag,channels,rate,_,align,bits=struct.unpack_from('<HHIIHH',chunks[b'fmt '])
assert (tag,channels,rate,bits)==(3,2,44100,32)
values=[v[0] for v in struct.iter_unpack('<f',chunks[b'data'])];assert all(math.isfinite(v) for v in values)
mono=[(values[i]+values[i+1])*.5 for i in range(0,len(values),2)]
# Put the strongest 10 ms impact transient near the start; retain the original decay.
window=round(rate*.01)
peak=max(range(0,len(mono)-window,window),key=lambda i:sum(s*s for s in mono[i:i+window]))
start=max(0,peak-round(rate*.015));clip=mono[start:]
fade_in=round(rate*.003);fade_out=min(round(rate*.03),len(clip)//4)
for i in range(fade_in):clip[i]*=i/fade_in
for i in range(fade_out):clip[-1-i]*=i/fade_out
gain=min(1.,.9/max(abs(v) for v in clip))
derived=out/'SW_SwordWave_Contact.wav'
with wave.open(str(derived),'wb') as w:
 w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',round(s*gain*32767)) for s in clip))
packages=['/Game/Asset/DownloadedAudio/UltraaxviiSwordContact/SW_SwordContact_Original','/Game/Skills/Greystone/Audio/SW_SwordWave_Contact','/Game/Asset/Audio/Libraries/DA_Audio_Default']
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
for p in packages:
 src=root/'Content'/(p.removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def import_sound(path,package):
 dest,name=package.rsplit('/',1);task=u.AssetImportTask()
 task.set_editor_properties(dict(filename=str(path),destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);sound=u.load_asset(package);assert isinstance(sound,u.SoundWave)
 sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
 assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
 return sound
original=import_sound(source,packages[0]);sound=import_sound(derived,packages[1])
assert abs(original.duration-len(mono)/rate)<.03 and abs(sound.duration-len(clip)/rate)<.03
skill=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');assert skill and skill.impact_sound is None
lib=u.load_asset(packages[2]);rows=list(lib.events)
selected=[e for e in rows if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==skill.skill_id]
assert len(selected)==1,'Expected one existing sword-wave hit profile'
entry=selected[0];previous=[s.get_path_name() for s in entry.sounds]
entry.set_editor_property('sounds',[sound])
lib.set_editor_property('events',rows);assert u.EditorAssetLibrary.save_loaded_asset(lib,False)
report=dict(author='ultraaxvii',license='CC0',source_url='https://freesound.org/people/ultraaxvii/sounds/591155/',original_sha256=hashlib.sha256(data).hexdigest(),
 original_duration=original.duration,crop_start=start/rate,impact_window=peak/rate,duration=sound.duration,processing='float stereo to PCM16 mono; strongest 10ms transient with 15ms lead; 3ms in/30ms out fade; unchanged pitch',
 gain=gain,sound=sound.get_path_name(),previous=previous,volume=entry.volume,cooldown=entry.cooldown,global_cooldown=entry.global_cooldown,
 flight=skill.projectile_sound.get_path_name(),backup=str(backup))
(out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('SWORD_CONTACT_CONFIGURED')
