import json,math,statistics,sys
from pathlib import Path
p=Path('Saved/RogueMobile')/sys.argv[1];r=json.loads((p/'evidence.json').read_text());out={}
for c in r['cases']:
 s=c['samples'];stop=[x for x in s if 3.1<x['t']-c['cast']<4.5];zero=next((x for x in stop if math.hypot(*x['velocity'][:2])<3),None);idle=next((x for x in stop if x['ground'].startswith('Idle|')),None)
 moving=[x for x in s if math.hypot(*x['velocity'][:2])>450 and x['ground'].startswith('Run|')];v=[]
 for side in ['left','right']:
  key=side+'_foot';local=key+'_component';floor=min((x[local][2] for x in moving),default=0)
  for a,b in zip(s,s[1:]):
   if a in moving and b in moving and max(a[local][2],b[local][2])<floor+5 and b['t']>a['t']:
    v.append(math.dist(a[key][:2],b[key][:2])/(b['t']-a['t']))
 out[c['name']]={'stop_idle_speed':math.hypot(*idle['velocity'][:2]) if idle else None,'idle_minus_rest_seconds':idle['t']-zero['t'] if idle and zero else None,'max_sample_yaw_step':max(abs((b['yaw']-a['yaw']+180)%360-180) for a,b in zip(s,s[1:])),'low_foot_world_speed_median':statistics.median(v) if v else None,'low_foot_pairs':len(v)}
print(json.dumps({'errors':r['errors'],'cases':out},indent=2));(p/'motion-audit.json').write_text(json.dumps({'errors':r['errors'],'cases':out},indent=2))
