"""Pose-flow audit and timestamp-paced continuous evidence. No asset writes."""
import json,math,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path('Saved/RogueMobile');report={}
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
for take in sys.argv[1:]:
    p=root/take;r=json.loads((p/'evidence.json').read_text(encoding='utf8'));rows=[]
    for c in r['cases']:
        moving=[s for s in c['samples'] if s['core_bow_layer'] and math.hypot(*s['velocity'][:2])>100]
        def weight(s,needle):
            return next((float(x.split('|')[0]) for x in s['pose_flow'].splitlines() if needle in x),0.)
        def extent(key):
            return [round(max(s[key][i] for s in moving)-min(s[key][i] for s in moving),3) for i in range(3)] if moving else []
        rows.append({'case':c['name'],'moving_core_samples':len(moving),'layered_weight_min_max':[min(weight(s,'AnimNode_LayeredBoneBlend') for s in moving),max(weight(s,'AnimNode_LayeredBoneBlend') for s in moving)] if moving else [],'ground_weight_min_max':[min(weight(s,'(Ground Locomotion->') for s in moving),max(weight(s,'(Ground Locomotion->') for s in moving)] if moving else [],'states':sorted(set(s['ground'].split('|')[0] for s in c['samples'])),'left_foot_component_extent_cm':extent('left_foot_component'),'right_foot_component_extent_cm':extent('right_foot_component'),'runtime_masks':sorted(set(x for s in moving for x in s['pose_flow'].splitlines() if x.startswith('MASK|')))})
        frames=[f for f in r['frames'] if f['case']==c['name'] and f['ok']]
        images=[];dur=[]
        for i,f in enumerate(frames):
            im=Image.open(p/f['file']).convert('RGB');w,h=im.size
            im=im.crop((w//2-270,h//2-190,w//2+300,h//2+220))
            draw=ImageDraw.Draw(im);draw.rectangle((0,0,570,49),fill=(20,20,25));draw.text((8,2),take+' | '+c['name']+' | PIE / nosound',font=font,fill='white');draw.text((8,25),'t = %.2fs (real-time)'%(f['t']-c['start']),font=font,fill='white')
            images.append(im);dur.append(max(10,round(((frames[i+1]['t']-f['t']) if i+1<len(frames) else .1)*1000)))
        if images:images[0].save(p/(c['name']+'.gif'),save_all=True,append_images=images[1:],duration=dur,loop=0,optimize=False)
    report[take]={'errors':r['errors'],'cases':rows}
(root/'leg-pose-audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
