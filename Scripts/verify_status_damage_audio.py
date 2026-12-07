"""Check PIE dispatch records against the actual status damage test window."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'Saved/StatusDamageAudio'
report=json.loads((out/'pie.json').read_text(encoding='utf-8'));assert not report['error'],report['error']
log=(root/'Saved/StatusDamageAudioPIE.log').read_text(encoding='utf-8',errors='replace')
pattern=re.compile(r'AudioDispatch event=(\S+).*?sound=(\S+) emitter=(\S+).*?time=([\d.]+).*?form=(\d+)')
events=[dict(event=e,sound=s,emitter=n,time=float(t),form=int(f)) for e,s,n,t,f in pattern.findall(log)]
results=[]
for target in report['targets']:
    ticks=[e for e in events if e['emitter']==target['name'] and target['start']+.2<e['time']<=report['end']]
    impacts=[e for e in ticks if e['event'].endswith('::DamageImpact')]
    assert impacts,f'No DOT sound for {target}'
    expected=4 if target['element']==3 else 6
    family='Fire_Hit_' if expected==4 else 'SW_Enchantment_Sizzle'
    assert all(e['form']==expected and family in e['sound'] for e in impacts),impacts
    assert not [e for e in ticks if e['event'].endswith(('::Hit','::SkillHit'))],ticks
    assert target['health_after_dot']<target['health_after_hit']
    results.append(dict(target=target['name'],element=target['element'],dispatches=len(impacts),sounds=sorted(set(e['sound'] for e in impacts))))
(out/'verification.json').write_text(json.dumps(dict(result='passed',targets=results),indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
