import json,re
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Saved/CriticalDedupe'
r=json.loads((out/'pie.json').read_text());assert r['result']=='passed',r
events=[];damage=[]
for line in (out/'pie.log').read_text(encoding='utf8',errors='replace').splitlines():
 m=re.search(r'AudioDispatch event=EUmbraAudioEvent::(Critical|CriticalVoice) .*time=([\d.]+)',line)
 if m:events.append((m[1],float(m[2])))
 m=re.search(r'DamageAudioSettlement target=(\S+) damage=([\d.]+).*time=([\d.]+)',line)
 if m and float(m[2])>0:damage.append((m[1],float(m[3])))
for case in r['cases']:
 hits=[d for d in damage if d[0] in case['targets'] and case['start']<=d[1]<=case['end']]
 cues=[e for e in events if case['start']<=e[1]<=case['end'] and e[0]=='Critical']
 voices=[e for e in events if case['start']<=e[1]<=case['end'] and e[0]=='CriticalVoice']
 assert len(hits)==3,(case,hits)
 assert len(cues)==1,(case,cues)
 assert len(voices)<=1,(case,voices)
 assert all(abs(h[1]-cues[0][1])<=.001 for h in hits)
 case.update(damage_count=len(hits),critical_cue_count=len(cues),critical_voice_count=len(voices))
(out/'validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
