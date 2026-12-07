"""Keep the complete approved historical plate; remove only its white background."""
from pathlib import Path
import sys,json,hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Saved/BannerPython'))
from PIL import Image
import numpy as np
folder=root/'SourceAssets/AntiqueMagicCircle'
source=Image.open(folder/'A2_14r_1280.png').convert('RGBA')
assert source.size==(1280,1316),source.size
pixels=np.asarray(source).astype(np.float32)
ink=(1-pixels[:,:,:3].mean(axis=2)/255)*(pixels[:,:,3]/255)
alpha=np.round(np.clip(ink,0,1)*255).astype('uint8')
rgba=np.full(pixels.shape,255,dtype='uint8');rgba[:,:,3]=alpha
texture=folder/'T_AntiqueMagicCircle.png';Image.fromarray(rgba).save(texture)
preview=Image.new('RGBA',source.size,(188,155,110,255))
lines=Image.new('RGBA',source.size,(65,42,21,255));lines.putalpha(Image.fromarray((alpha*.38).astype('uint8')))
preview.alpha_composite(lines);preview.convert('RGB').save(root/'Saved/AntiqueMagicCircle/ink_preview.png')
record={
 'candidate':'M2: A2 14r.svg, recovered from the prior material review',
 'source_page':'https://commons.wikimedia.org/wiki/File:A2_14r.svg',
 'original_url':'https://upload.wikimedia.org/wikipedia/commons/5/51/A2_14r.svg',
 'raster_url':'https://upload.wikimedia.org/wikipedia/commons/thumb/5/51/A2_14r.svg/1280px-A2_14r.svg.png',
 'historical_source':'Key of Solomon, manuscript Additional 10862, folio 14r; source commentary dates manuscript to circa 17th century',
 'historical_reference':'https://www.esotericarchives.com/solomon/ksol.htm',
 'credits':'Original uploader PHDrillSergeant; SVG conversion Simo ubuntu (2008-06-01)',
 'rights_as_published':'Commons: PD-old / Public Domain Mark 1.0; page also requests a US public-domain tag. This is recorded, not represented as a worldwide legal clearance.',
 'rights_link':'https://creativecommons.org/publicdomain/mark/1.0/',
 'verified_date':'2026-11-25',
 'processing':{'crop':None,'full_plate_preserved':True,'alpha':'inverse grayscale * original alpha','rgb':'white for editable UMG tint','redrawn':False},
 'asset_path':'/Game/Asset/AntiqueMagicCircle/T_AntiqueMagicCircle',
 'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.suffix in ['.svg','.png']}}
(folder/'source.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
assert Image.open(texture).size==source.size
print(json.dumps({'size':list(source.size),'alpha_range':[int(alpha.min()),int(alpha.max())],'full_plate_preserved':True}))
