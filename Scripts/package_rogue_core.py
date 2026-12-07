import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text(encoding='utf8'));assert not r['error'],r['error']
log=p.with_suffix('.log').read_text(encoding='utf8',errors='replace')
arrows=[(a,s,float(t)) for a,s,t in re.findall(r'\[Arrow\] Launch arrow=(\S+) skill=(\S+) time=([\d.]+)',log)]
audit=[];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
labels={'five':'核心快射 · 五箭','speed2':'核心快射 · 双倍攻速','penetrating':'核心穿射 · 单次35资源','cancel_before':'释放前取消','cancel_after':'首箭后移动取消','spam':'反复点击 · 不重置起手','switch':'快射／穿射模式切换','empty':'资源不足 · 不释放'}
for i,c in enumerate(r['cases']):
 end=r['cases'][i+1]['start'] if i+1<len(r['cases']) else 1e9
 aa=[a for a in arrows if c['start']<=a[2]<end]
 drops=[round(b[1]-a[1],3) for a,b in zip(c['resources'],c['resources'][1:]) if a[1]-b[1]>10]
 audit.append(dict(name=c['name'],arrows=len(aa),skills=[a[1] for a in aa],intervals=[round(b[2]-a[2],4) for a,b in zip(aa,aa[1:])],resource_drops=drops,before=c['resource_before'],after=c['resource_after']))
 fs=[f for f in r['frames'] if f['case']==i and c['cast']-.4<=f['t']<=c['cast']+(4.6 if c['name'] in ['spam','switch'] else 2.5)]
 ims=[];times=[]
 for f in fs:
  im=Image.open(p/f['file']).convert('RGB');im.thumbnail((1100,650));d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,32),fill='#111111');d.text((10,3),labels[c['name']]+' | 实机原速 · 无声',font=font,fill='white');ims.append(im.quantize(colors=192));times.append(f['t'])
 ims[0].save(p/(c['name']+'.gif'),save_all=True,append_images=ims[1:],duration=[max(10,round((times[j+1]-times[j])*100)*10) if j+1<len(times) else 70 for j in range(len(times))],loop=0,optimize=True)
(p/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(audit,ensure_ascii=False,indent=2))
