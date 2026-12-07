"""Per-cast continuous excerpts, retaining actual sampled timing (no slow motion)."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text());assert not r['error']
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
labels={'Base':'基础（未附魔）','Ice':'冰','Fire':'火','Poison':'毒 · N'}
report=[]
for i,c in enumerate(r['cases']):
 fs=[f for f in r['frames'] if f['case']==i and c['cast']-.8<=f['t']<=c['cast']+2.2]
 ims=[];times=[]
 name=('Giant_' if c['giant_candidate'] else 'Normal_')+c['school']
 if c['skill']=='RapidFire':name='Rapid_'+c['school']
 if c.get('thin_wall'):name='ThinWall_'+c['school']
 for f in fs:
  im=Image.open(p/f['file']).convert('RGB');im.thumbnail((1100,650))
  d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,36),fill=(15,15,15))
  label='巨箭表现候选 · ' if c['giant_candidate'] else ('普通快射 · ' if c['skill']=='RapidFire' else '普通穿射 · ')
  if c.get('thin_wall'):label='巨箭薄墙测试 · '
  school_label='毒' if c['skill']=='RapidFire' and c['school']=='Poison' else labels[c['school']]
  d.text((10,3),label+school_label+' | 实机原速 · 无声',font=font,fill='white')
  ims.append(im.quantize(colors=192));times.append(f['t'])
 durations=[max(10,round((times[j+1]-times[j])*100)*10) if j+1<len(times) else 70 for j in range(len(times))]
 ims[0].save(p/(name+'.gif'),save_all=True,append_images=ims[1:],duration=durations,loop=0,optimize=True)
 report.append({'file':name+'.gif','start':times[0],'end':times[-1],'frames':len(ims),'speed':'original sampled timing'})
(p/'clips.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
