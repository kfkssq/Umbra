"""Audit native phase/launch events and package continuous, timestamp-paced PIE GIFs."""
import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text(encoding='utf8'))
log=p.with_suffix('.log').read_text(encoding='utf8',errors='replace')
launches=[{'arrow':a,'skill':s,'t':float(t)} for a,s,t in re.findall(r'\[Arrow\] Launch arrow=(\S+) skill=(\S+) time=([\d.]+)',log)]
phases=[{'skill':s,'phase':ph,'arrow':int(a),'t':float(t),'duration':float(d),'target':target} for s,ph,a,t,d,target in re.findall(r'\[BowPhase\] skill=(\S+) phase=(\S+) arrow=(\d+) time=([\d.]+) duration=([\d.]+) target=(\S+)',log)]
ground_cancels=[float(t) for t in re.findall(r'\[BowInput\] GroundCancel time=([\d.]+)',log)]
audit={'errors':r['errors'],'cases':[],'input':r['input'],'audio':False}
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for i,c in enumerate(r['cases']):
    end=r['cases'][i+1]['start'] if i+1<len(r['cases']) else 1e9
    ps=[x for x in phases if c['start']<=x['t']<end];aa=[x for x in launches if c['start']<=x['t']<end]
    completed=[x['arrow'] for x in ps if x['phase']=='Hold']
    expected=5 if c['slot']==0 else 1
    name=c['name'];cancel_case=name in ['ground_cancel','cost_cancel_before','cost_cancel_after','thin_wall','target_death','thermal_stun']
    checks={'launch_expectation':not aa if name in ['cost_empty','cost_cancel_before'] else bool(aa),'completed_round_counts':all(n==expected for n in completed) and (bool(completed) or cancel_case or name=='cost_empty'),
        'full_montage_weight':max(s['weight'] for s in c['samples'])>.95,'no_remaining_arrows':c.get('arrows_after')==0}
    release_times=[x['t'] for x in ps if x['phase']=='Release']
    checks['no_duplicate_release_launch']=len(aa)<=len(release_times) and len({a['arrow'] for a in aa})==len(aa)
    if name in ['ground_cancel','cost_cancel_before','cost_cancel_after']:
        event=next(e for e in c['events'] if e[0]=='ground_click');actual=next((t for t in ground_cancels if event[1]<=t<event[1]+.25),None)
        checks['ground_branch_received']=actual is not None
        checks['no_arrows_after_ground']=actual is not None and not any(a['t']>actual+.001 for a in aa)
    if name=='cost_last':checks['last_paid_round']=len(aa)==5 and min(s['resource'] for s in c['samples'])==0
    if name=='cost_cancel_before':checks['no_cost_before_release']=min(s['resource'] for s in c['samples'])==100
    if name=='cost_cancel_after':checks['single_cost_no_refund']=min(s['resource'] for s in c['samples'])==75 and len(aa)==1
    if name=='same_target':checks['one_prepare_despite_clicks']=len([x for x in ps if x['phase']=='Prepare'])==1
    if name=='switch_target':checks['new_target_new_prepare']=any(x['phase']=='Prepare' and x['target']==c['other'] for x in ps)
    moving=[x for x in aa if any(abs(s['t']-x['t'])<.06 and sum(v*v for v in s['velocity'])>2500 for s in c['samples'])]
    audit['cases'].append({'name':c['name'],'checks':checks,'completed_counts':completed,'launches':aa,'phases':ps,'moving_launches':len(moving),'events':c['events'],'resource_range':[min(s['resource'] for s in c['samples']),max(s['resource'] for s in c['samples'])]})
    fs=[f for f in r['frames'] if f['case']==c['name']];images=[]
    for f in fs:
        im=Image.open(p/f['file']).convert('RGB');im.thumbnail((1000,600));draw=ImageDraw.Draw(im);draw.rectangle((0,0,im.width,28),fill='#111111');draw.text((8,3),c['name']+' | 原速 PIE · Enhanced Input 注入 · 无声',font=font,fill='white');images.append(im.quantize(colors=128))
    if images:
        # Round cumulative timestamps, avoiding per-frame rounding drift.
        boundaries=[round((f['t']-fs[0]['t'])*100)*10 for f in fs]
        durations=[max(10,b-a) for a,b in zip(boundaries,boundaries[1:])]+[100]
        images[0].save(p/(c['name']+'.gif'),save_all=True,append_images=images[1:],duration=durations,loop=0,optimize=False)
        selected=fs[::max(1,len(fs)//12)][:12]
        sheet=Image.new('RGB',(1200,800))
        for j,f in enumerate(selected):
            im=Image.open(p/f['file']).convert('RGB');w,h=im.size;im=im.crop((w*.38,h*.3,w*.63,h*.7));im.thumbnail((300,240));x=(j%4)*300;y=(j//4)*265;sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x,y+240),'t=%.3f'%f['t'],font=font,fill='white')
        sheet.save(p/(c['name']+'-poses.jpg'))
(p/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
print(json.dumps({'errors':audit['errors'],'cases':[{k:v for k,v in c.items() if k not in ['launches','phases']} for c in audit['cases']]},indent=2))
