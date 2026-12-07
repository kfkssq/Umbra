"""Verify saved PIE evidence, including actual dispatch and nonrepeating variants."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'Saved/AttackSwing'
report = json.loads((out / 'pie.json').read_text(encoding='utf8'))
assert report['result'] == 'passed', report
log = (root / 'Saved/AttackSwingPIE.log').read_text(encoding='utf8')
events = [dict(event=m[1], sound=m[2], emitter=m[3], time=float(m[4])) for m in re.finditer(
    r'AudioDispatch event=EUmbraAudioEvent::(\w+) .*?sound=(\S+) emitter=(\S+) skill=\S+ time=([\d.]+)', log)]
results = []
for case in report['cases']:
    swings = [e for e in events if e['event'] == 'AttackSwing' and 'BP_UmbraPlayerCharacter' in e['emitter']
              and case['start'] <= e['time'] <= case['end']]
    hits = [e for e in events if e['event'] in ('Hit', 'DamageImpact') and case['start'] <= e['time'] <= case['end']]
    assert len(swings) >= 5
    assert all('/Attack/swordswing_' in e['sound'] for e in swings)
    assert all('swordswing_fast_01' not in e['sound'] for e in swings)
    assert all('swordswing_fast_02' in e['sound'] for e in swings)
    if 'OneHandedMace' in case['context']:
        assert not hits, 'Mace must not inherit sword impacts'
    else:
        assert hits and all('/Sword_On_Metal/Metal/Sword_On_Metal_Metal_' in e['sound'] for e in hits)
    results.append(dict(equipped=case['equipped'], swings=len(swings), hits=len(hits),
                        variants=sorted(set(e['sound'] for e in swings)), context=case['context']))
(out / 'validation.json').write_text(json.dumps(results, indent=2), encoding='utf8')
print(json.dumps(results, indent=2))
