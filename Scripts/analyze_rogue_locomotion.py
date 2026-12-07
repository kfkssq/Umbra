"""Compare support-foot world velocity on the controlled straight runs, and audio dispatch evidence."""
import json, math, re, statistics
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/'Saved/RogueLocomotion'
result={}
for label in ['Before','After','After30']:
    path=base/label/'samples.json'
    if not path.exists():continue
    data=json.loads(path.read_text())
    rows=[]
    for case in data['cases']:
        feet={}
        for foot in ['foot_l','foot_r']:
            slips=[]
            for p,q in zip(case['samples'],case['samples'][1:]):
                dt=q['t']-p['t']
                if not (.6<p['t']<2.8 and .003<dt<.1):continue
                if max(p[foot][2]-p['floor_z'],q[foot][2]-q['floor_z'])>8:continue
                if abs(q[foot][2]-p[foot][2])/dt>80:continue
                if math.hypot(*p['velocity'][:2])<case['speed']*.9:continue
                slips.append(math.hypot(q[foot][0]-p[foot][0],q[foot][1]-p[foot][1])/dt)
            feet[foot]={'samples':len(slips),'median_slip_cm_s':statistics.median(slips) if slips else None}
        steady=[r for r in case['samples'] if .6<r['t']<2.8]
        stopped=[r for r in case['samples'] if r['t']>3.7]
        rows.append({'speed':case['speed'],'rate':statistics.median(r['rate'] for r in steady),'feet':feet,
                     'stopped_speed_max':max(math.hypot(*r['velocity'][:2]) for r in stopped) if stopped else None,
                     'stopped_blend_max':max(r.get('movement_blend_alpha',-1) for r in stopped) if stopped else None})
    log=root/('Saved/RogueLocomotion'+label+'.log')
    text=log.read_text(encoding='utf8',errors='replace') if log.exists() else ''
    result[label]={'capture_result':data['result'],'error':data['error'],'cases':rows,
        'contacts':len(re.findall('FootContact foot=',text)),
        'footstep_dispatches':len(re.findall(r'AudioDispatch event=EUmbraAudioEvent::Footstep ',text))}
if 'Before' in result and 'After' in result:
    result['improvement']=[{'speed':a['speed'],'median_slip_reduction':1-statistics.mean(f['median_slip_cm_s'] for f in b['feet'].values())/statistics.mean(f['median_slip_cm_s'] for f in a['feet'].values())} for a,b in zip(result['Before']['cases'],result['After']['cases'])]
(base/'comparison.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
