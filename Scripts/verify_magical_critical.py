"""Validate real crit settlement timing, selection, progression and retained PCM tail."""
import json,re,wave,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'Saved/MagicalCritical'
state=json.loads((out/'pie.json').read_text());assert state['result']=='passed',state
settlements={};crits=[]
for line in (out/'pie.log').read_text(encoding='utf8',errors='replace').splitlines():
 m=re.search(r'DamageAudioSettlement target=(\S+) damage=([\d.]+).*time=([\d.]+)',line)
 if m and float(m[2])>0:settlements[m[1]]=float(m[3])
 m=re.search(r'AudioDispatch event=EUmbraAudioEvent::Critical .*sound=(\S+) emitter=(\S+) .*time=([\d.]+) pitch=([\d.]+)',line)
 if m:
  sound,emitter,t,pitch=m.groups();t=float(t);pitch=float(pitch)
  assert '/Audio/Damage/SW_MagicalCritical.' in sound
  assert abs(t-settlements[emitter])<=.001
  crits.append(dict(time=t,pitch=pitch))
normal,critical=state['cases']
assert not any(normal['start']<=c['time']<=normal['end'] for c in crits)
assert len(crits)==6,crits
assert [c['pitch'] for c in crits]==[1.,1.03,1.06,1.09,1.12,1.12],crits
with wave.open(str(out/'SW_MagicalCritical.wav'),'rb') as w:
 sr,ch,sw=w.getframerate(),w.getnchannels(),w.getsampwidth();raw=w.readframes(w.getnframes());duration=w.getnframes()/sr
 assert sw==2
 samples=struct.unpack('<'+'h'*(len(raw)//2),raw);peak=max(map(abs,samples))
 onset=next(i for i,x in enumerate(samples) if abs(x)>peak*.05)/(sr*ch)
 assert abs(duration-.8)<.001
 assert max(map(abs,samples[-ch:]))==0,'tail must end smoothly at zero'
report=dict(result='passed',crits=crits,source_duration=duration,onset_5percent_ms=onset*1000,shortest_tail_duration_at_cap=duration/1.12)
(out/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
