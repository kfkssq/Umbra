"""Label actual stock-system captures; keep recorded timing, no synthesized frames."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);r=json.loads((p/'report.json').read_text());font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
names={'A':'Sparrow 实体箭（静态模型）','B':'原版 Arrow','C':'原版 IceCrystal','D':'原版 FireBall','E':'原版 VenomDart','F1':'原版 Ice SlashTrail · 测试摆动','F2':'原版 Fire SlashTrail · 测试摆动','G':'原版 FireSmall Rate 001','H1':'原版箭命中','H2':'原版冰命中','H3':'原版火命中','H4':'原版毒命中'}
names.update(dict(I='原版 Iceicle3D',J='原版 MeteoriteStraight',K='原版 Comet',L='原版 PoisonSkullFish',M='原版 SonicBlade',N='原版 MagicLanceShuriken',O='原版 Basic Trail · 测试摆动',P='原版 TwoColor Trail · 测试摆动',Q='原版 Sword Fire',R='原版 FireTorch Loop',S='原版 FireSmall Loop',T='原版 FireMid Rate',U='原版 Hit ColdBlood',V='原版 Hit Blade',W='原版 Hit Explosion',X='原版 EXP Small'))
sheet=Image.new('RGB',(960,270*((len(r['items'])+1)//2)))
for k,item in enumerate(r['items']):
 ims=[];times=[]
 for f in item['frames']:
  path=Path(f['file'])
  if not path.exists():continue
  im=Image.open(path).convert('RGB')
  # Same central crop for every asset, removing viewport pillarboxing only for readability.
  cx,cy=im.width//2,im.height//2
  im=im.crop((cx-500,cy-300,cx+500,cy+300));im.thumbnail((720,432))
  d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,32),fill=(15,15,15));d.text((8,3),item['id']+'  '+names[item['id']],font=font,fill='white')
  ims.append(im);times.append(f['t'])
 if not ims:continue
 durations=[max(20,round((times[i+1]-times[i])*100)*10) if i+1<len(times) else 100 for i in range(len(times))]
 ims[0].save(p/(item['id']+'.gif'),save_all=True,append_images=ims[1:],duration=durations,loop=0,optimize=True)
 im=ims[min(20 if item['id']=='G' else 5,len(ims)-1)].copy();im.save(p/(item['id']+'.png'));im.thumbnail((480,270));sheet.paste(im,((k%2)*480,(k//2)*270))
 print(item['id'],len(ims),sum(durations))
sheet.save(p/'Overview.jpg')
