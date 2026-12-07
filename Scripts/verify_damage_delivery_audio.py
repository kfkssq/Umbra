"""Correlate actual PIE audio dispatch to each target/time window and phase."""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rock_only = '--rock-only' in sys.argv
out = root / 'Saved' / ('RockCrackAudio' if rock_only else 'DamageAudio')
report = json.loads((out / 'pie.json').read_text(encoding='utf8'))
assert report.get('result') == 'passed', report.get('error')
log = (root / 'Saved' / ('RockCrackAudioPIE.log' if rock_only else 'DamageAudioPIE.log')).read_text(encoding='utf8', errors='replace')
events = []
for line in log.splitlines():
    if 'AudioDispatch event=' not in line: continue
    row = dict(re.findall(r'(\w+)=([^\s]+)', line))
    events.append(row)
checks = []
for case in report['cases']:
    heard = [r for r in events if r.get('emitter') == case['target'] and case['start'] <= float(r['time']) <= case['end']]
    assert not any(r['event'].endswith('::Hit') or r['event'].endswith('::SkillHit') for r in heard), case
    impacts = [r for r in heard if r['event'].endswith('::DamageImpact')]
    assert impacts, case
    material = {1: 'Flesh', 2: 'Metal', 3: 'Wood'}[case['surface']]
    kind = case['kind']
    expected = {'basic':(1,0), 'wave':(3,0), 'storm':(1,0), 'rock_center':(2,1), 'rock_crack':(4,2), 'rock_ring':(2,3)}
    if kind == 'lava':
        assert any(r['form'] == '2' and r['phase'] == '4' for r in impacts), ('no landing', case, impacts)
        assert any(r['form'] == '4' and r['phase'] == '5' for r in impacts), ('no periodic burn', case, impacts)
    else:
        form, phase = expected[kind]
        assert any(int(r['form']) == form and int(r['phase']) == phase for r in impacts), (case, impacts)
    for row in impacts:
        assert int(row['surface']) == case['surface'], (case, row)
        form = int(row['form'])
        family = {1: 'Sword_On_' + material, 2: ('Metal_Armour_Break_' if material == 'Metal' else 'Club_On_' + material), 3: 'SW_EpicSpellImpact', 4: 'Fire_Hit_'}[form]
        assert family in row['sound'], (case, row)
        if row['phase'] == '5': assert form == 4
    checks.append(dict(kind=kind, surface=material, events=len(impacts), forms=sorted(set(r['form'] for r in impacts)),
        phases=sorted(set(r['phase'] for r in impacts)), sounds=sorted(set(r['sound'] for r in impacts))))
assert len(checks) == (9 if rock_only else 21)
assert 'Missing DamageImpact' not in log
(out / 'verification.json').write_text(json.dumps(dict(result='passed', cases=checks), indent=2), encoding='utf8')
print(f'PASS: {len(checks)} actual skill/material cases; delivery phases and legacy exclusion verified.')
