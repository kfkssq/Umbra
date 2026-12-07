"""Create a continuous GIF paced by recorded game timestamps. Requires Pillow."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(sys.argv[1]);r=json.loads((p/'evidence.json').read_text(encoding='utf8'))
frames=r['frames'];images=[];durations=[]
for i,f in enumerate(frames):
    im=Image.open(p/f['file']).convert('RGB');im.thumbnail((960,540))
    ImageDraw.Draw(im).text((8,8),f"{f['case']} | original speed | PIE handlers | no audio",fill='white',stroke_width=2,stroke_fill='black')
    images.append(im.quantize(colors=128))
    durations.append(max(10,round(((frames[i+1]['t']-f['t']) if i+1<len(frames) else .1)*1000/10)*10))
assert images,'No captured frames'
images[0].save(p/'continuous.gif',save_all=True,append_images=images[1:],duration=durations,loop=0,optimize=False)
print(json.dumps({'errors':r['errors'],'frames':len(frames),'duration_seconds':sum(durations)/1000,'cases':[{'name':c['name'],'result':c.get('result'),'expected':c['release_expected'],'spawns':c['spawns'],'peak_weight':max((s['weight'] for s in c['samples']),default=0)} for c in r['cases']]},indent=2))
