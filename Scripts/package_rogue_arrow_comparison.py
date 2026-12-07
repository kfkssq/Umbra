"""Encode real captured frames at their sampled timing. No invented intermediate frames."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
folder=Path(sys.argv[1]);r=json.loads((folder/'evidence.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
labels={'Base':'基础','Ice':'冰','Fire':'火','Poison':'毒','RapidFire':'快射','PenetratingShot':'穿射重箭'}
for skill in ['RapidFire','PenetratingShot']:
    frames=[f for f in r['frames'] if r['cases'][f['case']]['skill']==skill]
    images=[];dur=[]
    for i,f in enumerate(frames):
        im=Image.open(folder/f['file']).convert('RGB')
        im.thumbnail((1100,650))
        draw=ImageDraw.Draw(im);c=r['cases'][f['case']]
        draw.rectangle((0,0,im.width,40),fill=(18,18,18))
        variant='巨箭表现候选' if c.get('giant_candidate') else labels[skill]
        draw.text((14,4),variant+' · '+labels[c['school']]+'  |  UE 实机 · 原速 · 无声',font=font,fill='white')
        images.append(im.quantize(colors=192))
        gap=frames[i+1]['t']-f['t'] if i+1<len(frames) else .08
        dur.append(max(10,round(gap*100)*10))
    if images:
        images[0].save(folder/(skill+'.gif'),save_all=True,append_images=images[1:],duration=dur,loop=0,optimize=False)
        print(skill,len(images),sum(dur)/1000)
