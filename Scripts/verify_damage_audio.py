"""Verify authoritative settlement/dispatch timing in the real-attack PIE log."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'Saved/DamageAudio'
state=json.loads((out/'pie.json').read_text(encoding='utf8'));assert state['result']=='passed',state
settlements={};events=[]
for line in (out/'pie.log').read_text(encoding='utf8',errors='replace').splitlines():
 m=re.search(r'DamageAudioSettlement target=(\S+) damage=([\d.]+).* time=([\d.]+)',line)
 if m and float(m[2])>0:settlements[m[1]]=float(m[3])
 m=re.search(r'AudioDispatch event=EUmbraAudioEvent::(Hit|Critical) .*sound=(\S+) emitter=(\S+) .*time=([\d.]+)',line)
 if m:
  event,sound,emitter,t=m.groups();t=float(t)
  assert emitter in settlements
  delta=t-settlements[emitter];assert abs(delta)<=.001,(event,delta)
  assert ('SW_SwordImpact' if event=='Hit' else 'SW_CriticalAccent') in sound
  events.append(dict(event=event,sound=sound,time=t,settlement_delta_ms=delta*1000))
for case in state['cases']:
 hits=[e for e in events if case['start']<=e['time']<=case['end'] and e['event']=='Hit']
 crits=[e for e in events if case['start']<=e['time']<=case['end'] and e['event']=='Critical']
 assert len(hits)>=4,(case,hits)
 assert len(crits)==(len(hits) if case['critical'] else 0),(case,crits)
 case.update(hit_count=len(hits),critical_count=len(crits),variants=len({e['sound'] for e in hits}))
report=dict(cases=state['cases'],events=events,max_dispatch_delta_ms=max(abs(e['settlement_delta_ms']) for e in events))
(out/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(dict(cases=report['cases'],max_dispatch_delta_ms=report['max_dispatch_delta_ms']),indent=2))
