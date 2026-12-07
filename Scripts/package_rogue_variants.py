"""Package timestamped PIE excerpts; audit native launches rather than sampled actor counts."""
import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text(encoding='utf8'));assert not r['error'],r['error']
log=(p.parent/(p.name+'.log')).read_text(encoding='utf8',errors='replace')
launches=[(m[0],m[1],float(m[2])) for m in re.findall(r'\[Arrow\] Launch arrow=(\S+) skill=(\S+) time=([\d.]+)',log)]
secondaries=re.findall(r'\[Arrow\] Secondary parent=(\S+) arrow=(\S+) skill=(\S+) multiplier=([\d.]+)',log)
collisions=[(m[0],m[1],float(m[2])) for m in re.findall(r'\[Arrow\] Collision arrow=(\S+) target=(\S+) skill=\S+ time=([\d.]+)',log)]
schools=dict(re.findall(r'\[Arrow\] Launch arrow=(\S+)[^\n]* school=(\d+)',log))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
labels={'cold_lowfps':'首次快射 · 8 FPS 测试','base':'基础快射','accelerated':'加速快射','bounce':'弹射快射','split':'分裂穿射','giant':'巨箭穿射','cancel_after':'首箭后移动取消','cancel_before':'释放前显式取消','held':'按住施放 · 正常冷却','speed_snapshot':'施放中改变攻速','speed_double':'双倍攻速','school_snapshot':'施放中切换附魔','giant_wall':'巨箭 · 薄墙阻挡'}
expected={'split':1,'giant':1,'cancel_after':1,'cancel_before':0,'held':3,'giant_wall':1}
audit=[]
for i,c in enumerate(r['cases']):
 end=r['cases'][i+1]['start'] if i+1<len(r['cases']) else 1e9
 primary=[a for a in launches if c['cast']<=a[2]<end]
 children=[a for a in secondaries if a[0] in {x[0] for x in primary}]
 allnames={x[0] for x in primary}|{x[1] for x in children}
 hits=[h for h in collisions if h[0] in allnames]
 pairs=[(h[0],h[1]) for h in hits]
 intervals=[round(primary[j+1][2]-primary[j][2],4) for j in range(len(primary)-1)]
 family={a[1]:a[0] for a in children}
 family_pairs=[(family.get(h[0],h[0]),h[1]) for h in hits]
 audit.append(dict(name=c['name'],primary_count=len(primary),expected=expected.get(c['name'],3),count_pass=len(primary)==expected.get(c['name'],3),intervals=intervals,secondary_count=len(children),unique_arrow_target_pairs=len(set(pairs))==len(pairs),unique_family_target_pairs=len(set(family_pairs))==len(family_pairs),trails=c['trails_after_recovery'],schools=[schools.get(a[0],'not logged') for a in primary],hit_targets=[h[1] for h in hits],health_unchanged=c['health_before']==c['health_after']))
 fs=[f for f in r['frames'] if f['case']==i and c['cast']-.6<=f['t']<=c['cast']+(6.5 if c['name']=='held' else 2.2)]
 ims=[];times=[]
 for f in fs:
  im=Image.open(p/f['file']).convert('RGB');im.thumbnail((1100,650));d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,34),fill='#111111');d.text((10,3),labels[c['name']]+' | 实机原速 · 无声',font=font,fill='white');ims.append(im.quantize(colors=192));times.append(f['t'])
 duration=[max(10,round((times[j+1]-times[j])*100)*10) if j+1<len(times) else 70 for j in range(len(times))]
 ims[0].save(p/(c['name']+'.gif'),save_all=True,append_images=ims[1:],duration=duration,loop=0,optimize=True)
(p/'native-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(audit,ensure_ascii=False,indent=2))
