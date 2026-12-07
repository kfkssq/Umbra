"""Audit actual runtime events/pose flow and timestamp-paced continuous recordings."""
import json,re,sys,math,statistics
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text(encoding='utf8'))
log=p.with_suffix('.log').read_text(encoding='utf8',errors='replace')
releases=[{'time':float(t),'elapsed':float(e),'target':a} for e,t,a in re.findall(r'\[CastCadence\] Release elapsed=([\d.]+) time=([\d.]+) target=(\S+)',log)]
contacts=[{'projectile':a,'target':b,'time':float(t),'applied':int(n)} for a,b,t,n in re.findall(r'\[WaveContact\] projectile=(\S+) target=(\S+) time=([\d.]+) applied=(\d)',log)]
def weight(s,key):return max([float(x.split('|')[0]) for x in s['pose_flow'].splitlines() if key in x and not x.startswith('MASK')] or [0])
report={'errors':r['errors'],'cases':[],'input':r['input'],'audio':False}
for i,c in enumerate(r['cases']):
 end=r['cases'][i+1]['start'] if i+1<len(r['cases']) else 1e10
 rr=[x for x in releases if c['start']<=x['time']<end];cc=[x for x in contacts if c['start']<=x['time']<end]
 intervals=[b['time']-a['time'] for a,b in zip(rr,rr[1:])]
 moving=[s for s in c['samples'] if s['montage']=='AM_SlashWave' and math.hypot(*s['velocity'][:2])>100]
 def extent(key):return [max(s[key][j] for s in moving)-min(s[key][j] for s in moving) for j in range(3)] if moving else []
 def bounds(key):return [min(weight(s,key) for s in moving),max(weight(s,key) for s in moving)] if moving else []
 checks={'no_remaining_projectiles':c.get('remaining_projectiles')==0,'no_duplicate_contacts':len(cc)==len({(x['projectile'],x['target']) for x in cc}),'resource_preserved':max(s['resource'] for s in c['samples'])-min(s['resource'] for s in c['samples'])<.01}
 for event in c['events']:
  if event[0] in ['cancel','end_ground','thermal_control','injected_stun_tag','player_lethal_damage']:
   # Pointer action is consumed on the next frame; native GroundCancel log supplies the exact cancellation.
   cancel=[float(t) for t in re.findall(r'\[BowInput\] GroundCancel time=([\d.]+)',log) if event[1]-.001<=float(t)<event[1]+.3]
   at=cancel[0] if cancel and event[0] in ['cancel','end_ground'] else event[1]
   checks['no_release_after_'+event[0]]=not any(x['time']>at+.001 for x in rr)
 if c['name'].endswith('cancel_before'):checks['zero_releases']=not rr
 if c['name']=='switch':checks['new_target']=bool(rr) and all(x['target']==c['other'] for x in rr)
 report['cases'].append({'name':c['name'],'speed':c['speed'],'releases':rr,'contacts':cc,'intervals':intervals,'median_interval':statistics.median(intervals) if intervals else None,'checks':checks,'layer_weight':bounds('AnimNode_LayeredBoneBlend'),'ground_weight':bounds('(Ground Locomotion->'),'foot_extent':extent('left_foot_component'),'states':sorted(set(s['ground'].split('|')[0] for s in c['samples'])),'masks':sorted(set(x for s in moving for x in s['pose_flow'].splitlines() if x.startswith('MASK'))),'target_final_health':c['samples'][-1]['target_health']})
(p/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps([{k:c[k] for k in ['name','median_interval','checks','ground_weight','layer_weight','foot_extent','states','target_final_health']} for c in report['cases']],indent=2))
if '--gif' in sys.argv:
 from PIL import Image,ImageDraw
 for c in r['cases']:
  frames=[f for f in r['frames'] if f['case']==c['name']];images=[];dur=[]
  for j,f in enumerate(frames):
   im=Image.open(p/f['file']).convert('RGB');im.thumbnail((960,540));ImageDraw.Draw(im).text((8,8),c['name']+' | original speed | Enhanced Input | no audio',fill='white',stroke_width=2,stroke_fill='black');images.append(im.quantize(colors=128))
   dur.append(max(1,round(((frames[j+1]['t']-f['t']) if j+1<len(frames) else .07)*100)))
  # GIF delays are multiples of 10 ms; preserve the full continuous case, including stopping/recovery.
  if images:images[0].save(p/(c['name']+'.gif'),save_all=True,append_images=images[1:],duration=[x*10 for x in dur],loop=0,optimize=False)
