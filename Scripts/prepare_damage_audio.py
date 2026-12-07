"""Derive onset-aligned impacts from licensed local BattleSoundLibrary source PCM."""
import json, math, struct, wave
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/DamageAudio';(out/'Wav').mkdir(parents=True,exist_ok=True)
rows=json.loads((root/'Saved/BattleSoundImport/import-manifest.json').read_text(encoding='utf8'))
index={r['package']:r for r in rows}
base='/Game/Asset/BattleSoundLibrary/'
def read(package):
 r=index[base+package]
 with wave.open(r['file'],'rb') as w:
  ch,sw,sr=w.getnchannels(),w.getsampwidth(),w.getframerate();raw=w.readframes(w.getnframes())
 data=[int.from_bytes(raw[i:i+sw],'little',signed=True)/2**(sw*8-1) for i in range(0,len(raw)-sw+1,sw)]
 data=[sum(data[i:i+ch])/ch for i in range(0,len(data)-ch+1,ch)]
 return data,sr,r
def stats(data,sr):
 peak=max(map(abs,data));onset=next(i for i,v in enumerate(data) if abs(v)>=peak*.05)
 return dict(duration=len(data)/sr,peak=peak,onset_ms=onset/sr*1000,peak_ms=max(range(len(data)),key=lambda i:abs(data[i]))/sr*1000)
audit=[]
for i in [0,31,62,93,124]:
 data,sr,r=read('Combined_Clips__Battle/Sword/OnFlesh/SwordOnFlesh_'+str(i))
 audit.append(dict(package=r['package'],**stats(data,sr)))
recipes=[]
sources=[('SwordImpact'+str(i),'Battle/Sword/Sword_On_Flesh/Impact/Sword_On_Flesh_Impact_'+str(i),.48) for i in range(1,6)]
sources.append(('CriticalAccent','Magic__Mono/HolyLight/Hit/HolyLight_Hit_2_M',.32))
for name,package,length in sources:
 data,sr,r=read(package);before=stats(data,sr)
 peak=max(map(abs,data));onset=next(i for i,v in enumerate(data) if abs(v)>=peak*.05)
 start=max(0,onset-round(sr*.001));data=data[start:start+round(length*sr)]
 # Short clean attack; fade the tail, without a combined clip's preceding weapon swing.
 for i in range(len(data)):data[i]*=min(1.,i/(sr*.0005),(len(data)-1-i)/(sr*.06))
 peak=max(map(abs,data));data=[v*.8/peak for v in data]
 path=out/'Wav'/('SW_'+name+'.wav')
 with wave.open(str(path),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(struct.pack('<'+'h'*len(data),*[round(v*32767) for v in data]))
 recipes.append(dict(name=name,file=str(path),source=r,trim_seconds=start/sr,before=before,after=stats(data,sr)))
(out/'recipes.json').write_text(json.dumps(dict(old_combined=audit,clips=recipes),indent=2),encoding='utf8')
print(json.dumps(dict(old_combined=audit,new=[dict(name=r['name'],**r['after']) for r in recipes]),indent=2))
