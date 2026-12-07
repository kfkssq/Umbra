import json,re,statistics
from pathlib import Path
p=Path('Saved/RogueMobile');r=json.loads((p/'SpeedAfter/evidence.json').read_text());log=(p/'speed-after.log').read_text(encoding='utf8',errors='replace')
ph=[dict(skill=s,phase=phase,index=int(i),t=float(t),duration=float(d)) for s,phase,i,t,d in re.findall(r'\[BowPhase\] skill=(\S+) phase=(\S+) arrow=(\d+) time=([\d.]+) duration=([\d.]+)',log)]
aa=[dict(arrow=a,skill=s,t=float(t)) for a,s,t in re.findall(r'\[Arrow\] Launch arrow=(\S+) skill=(\S+) time=([\d.]+)',log)]
out={'errors':r['errors'],'definitions':r['definitions'],'cases':[]}
for i,c in enumerate(r['cases']):
 end=r['cases'][i+1]['start'] if i+1<len(r['cases']) else 1e9
 ps=[x for x in ph if c['start']<=x['t']<end]; arrows=[a for a in aa if c['start']<=a['t']<end]
 releases=[x for x in ps if x['phase']=='Release'];holds=[x for x in ps if x['phase']=='Hold']
 if c['slot']==0: gaps=[b['t']-a['t'] for a,b in zip(releases,releases[1:]) if b['index']==a['index']+1]
 else:gaps=[b['t']-a['t'] for a,b in zip(releases,releases[1:])]
 expected=5 if c['slot']==0 else 1
 cancelled=[x for x in c['events'] if x[0]=='ground_click']
 rejected=[x for x in releases if not any(abs(a['t']-x['t'])<.0002 for a in arrows)]
 rejection_health=[min(c['samples'],key=lambda sample:abs(sample['t']-x['t']))['target_health'] for x in rejected]
 out['cases'].append({'name':c['name'],'speed':c['speed'],'arrows':len(arrows),'median_arrow_interval':statistics.median(gaps) if gaps else None,'completed_counts':[x['index'] for x in holds],'correct_completed_counts':bool(holds) and all(x['index']==expected for x in holds),'release_attempts':len(releases),'dead_target_release_rejections':len(rejected),'rejected_target_health':rejection_health,'release_accounting_valid':len(arrows)<=len(releases) and all(h<=0 for h in rejection_health),'no_same_timestamp_launches':len(set(a['t'] for a in arrows))==len(arrows),'prepare_count':sum(x['phase']=='Prepare' for x in ps),'no_launch_after_cancel':not any(a['t']>cancelled[0][1]+.001 for a in arrows) if cancelled else None,'remaining_arrows':c['arrows_after'],'phase_durations':{phase:sorted(set(x['duration'] for x in ps if x['phase']==phase)) for phase in ['Prepare','Draw','Release','Recover']}})
(p/'SpeedRepair/audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
