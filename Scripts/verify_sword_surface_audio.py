"""Validate actual target-specific audio dispatch from the surface PIE smoke test."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'Saved/SwordSurfaceAudio'
report = json.loads((out / 'pie.json').read_text(encoding='utf8'))
assert report['result'] == 'passed', report
log = (root / 'Saved/SwordSurfaceAudioPIE.log').read_text(encoding='utf8')
events = [dict(event=m[1], sound=m[2], emitter=m[3], time=float(m[4])) for m in re.finditer(
    r'AudioDispatch event=EUmbraAudioEvent::(\w+) .*?sound=(\S+) emitter=(\S+) skill=\S+ time=([\d.]+)', log)]
result = []
for case in report['cases']:
    hits = [e for e in events if e['event'] in ('Hit', 'DamageImpact') and e['emitter'] == case['target']
        and case['start'] <= e['time'] <= case['end']]
    assert len(hits) >= 5, case
    expected = '/Sword_On_' + case['material'] + '/' + case['material'] + '/'
    assert all(expected in e['sound'] for e in hits), hits
    assert len(set(e['sound'] for e in hits)) >= 2
    assert all(a['sound'] != b['sound'] for a, b in zip(hits, hits[1:]))
    swings = [e for e in events if e['event'] == 'AttackSwing' and 'BP_UmbraPlayerCharacter' in e['emitter']
        and case['start'] <= e['time'] <= case['end']]
    assert len(swings) >= 5 and all('swordswing_fast_02' in e['sound'] for e in swings)
    result.append(dict(case=case['name'], hits=len(hits), material=case['material'], variants=len(set(e['sound'] for e in hits))))
(out / 'validation.json').write_text(json.dumps(result, indent=2), encoding='utf8')
print(json.dumps(result, indent=2))
