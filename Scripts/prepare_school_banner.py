"""Engineering mask only: original PNG bytes/alpha are never changed or repainted."""
from pathlib import Path
import sys, shutil, json, hashlib
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Saved/BannerPython'))
from PIL import Image, ImageDraw
import numpy as np

out = root/'SourceAssets/SchoolBannerMaster'; out.mkdir(parents=True, exist_ok=True)
review = root/'Saved/SchoolBannerDynamic'; review.mkdir(parents=True, exist_ok=True)
source = Path(r'C:\Users\kfkssq\Pictures\5e49c82e_0_0.png')
shutil.copy2(source, out/'T_Banner_Base.png')
im = Image.open(source).convert('RGBA'); assert im.size == (1024,1024)
# Supersampled contours follow this approved master, in source-pixel coordinates.
S=4; mask=Image.new('L',(1024*S,1024*S)); d=ImageDraw.Draw(mask)
def polygon(points, fill=255): d.polygon([(round(x*S),round(y*S)) for x,y in points],fill=fill)
def curve(a,b,c,e,n=45):
    return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*e[k] for k in (0,1)) for t in np.linspace(0,1,n)]
top=curve((334,124),(427,223),(592,219),(690,124))
polygon(top+[(684,211),(683,619),(687,662),(695,714),(685,735),(513,925),(341,735),(332,714),(339,639),(340,208)])
# Keep narrow embroidered gold lines intact, including both nested chevrons.
for points,width in [([(362,157),(362,756),(513,894),(664,758),(664,155)],3.5),
                     ([(370,165),(370,754),(513,884),(655,754),(655,165)],3.5)]:
    d.line([(int(x*S),int(y*S)) for x,y in points],fill=0,width=int(width*S),joint='curve')
# Side cloth ties; metal pole/caps, knot ornaments and tassels are excluded.
polygon([(298,126),(318,129),(324,165),(323,228),(309,215),(303,206),(285,216),(267,216),(285,195),(291,172)])
polygon([(699,127),(717,129),(727,190),(733,258),(739,351),(736,367),(724,362),(712,362),(699,364),(696,244),(694,169)])
polygon([(705,366),(732,369),(719,391),(706,408)])
mask=mask.resize(im.size,Image.Resampling.LANCZOS)
m=np.asarray(mask).copy(); alpha=np.asarray(im)[:,:,3]
m[alpha==0]=0
mask=Image.fromarray(m);mask.save(out/'T_Banner_ClothMask.png')
rgba=np.asarray(im).copy(); tint=np.zeros_like(rgba);tint[:,:,:3]=[40,235,145];tint[:,:,3]=(m*.5).astype('uint8')
bg=Image.new('RGBA',im.size,(30,30,34,255));bg.alpha_composite(im);bg.alpha_composite(Image.fromarray(tint));bg.convert('RGB').save(review/'mask_overlay.png')
mask.save(review/'cloth_mask.png')
(out/'source.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'size':im.size,'base_unchanged':True,'license':'User supplied; author/license not supplied','mask':'Supersampled traced cloth contours; gold trim excluded; outside-alpha forced black'},indent=2),encoding='utf8')
print('Mask and unchanged base prepared',out)

