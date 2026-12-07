"""Offline reference for the exact linear-light UI shader, not generated artwork."""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'Saved/BannerPython'))
from PIL import Image,ImageDraw,ImageFont
import numpy as np
out=root/'Saved/SchoolBannerDynamic';out.mkdir(parents=True,exist_ok=True)
base=Image.open(root/'SourceAssets/SchoolBannerMaster/T_Banner_Base.png').convert('RGBA')
mask=np.asarray(Image.open(root/'SourceAssets/SchoolBannerMaster/T_Banner_ClothMask.png').convert('L'))/255.
pixels=np.asarray(base);rgb=pixels[:,:,:3]/255.
def linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def srgb(v):return np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055)
def hexrgb(h):return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
original=linear(rgb);shade=(original@np.array([.2126,.7152,.0722]))/.25
rows=[('Neutral',None,None,None),('Fire','783329','DDB477','fire'),('Cold','315675','C1DCE8','snow'),('Lightning','514077','CDB7F0','energy'),('Radiant','C3B28B','D9BA78','star'),('Poison','777C37','C5CF81','drop'),('Shadow','33303F','B6A1CC','skull')]
sheet=Image.new('RGB',(2240,410),(24,24,29));draw=ImageDraw.Draw(sheet)
for i,(name,tint,ink,icon) in enumerate(rows):
    result=pixels.copy()
    if tint:
        colored=np.clip(linear(hexrgb(tint))[None,None,:]*shade[:,:,None],0,1)
        mixed=original*(1-mask[:,:,None])+colored*mask[:,:,None]
        result[:,:,:3]=np.round(np.clip(srgb(mixed),0,1)*255).astype('uint8')
    assert np.array_equal(result[:,:,3],pixels[:,:,3])
    assert np.array_equal(result[:,:,:3][mask==0],pixels[:,:,:3][mask==0])
    im=Image.fromarray(result)
    if icon:
        file=('items/fg4_icons_emblemSkull_result.png' if icon=='skull' else f'flat/fg4_iconsFlat_{icon}_result.png')
        emblem=Image.open(root/'Content/Asset/fantasy_gui_4/sources/png/icons'/file).convert('RGBA')
        e=np.asarray(emblem).copy(); e[:,:,:3]=np.round(e[:,:,:3]*hexrgb(ink)).astype('uint8');e[:,:,3]=np.round(e[:,:,3]*.86).astype('uint8')
        emblem=Image.fromarray(e);emblem.thumbnail((190,190),Image.Resampling.LANCZOS)
        im.alpha_composite(emblem,(512-emblem.width//2,487-emblem.height//2))
    im.save(out/f'banner_{name}.png')
    im.thumbnail((360,360),Image.Resampling.LANCZOS)
    sheet.paste(im,(i*320-20,20),im);draw.text((i*320+125,380),name,fill=(225,210,177))
sheet.save(out/'all_schools_reference.png')
checks={'dimensions':base.size,'alpha_unchanged':True,'outside_mask_rgb_unchanged':True,'pole_mask':int(mask[103,500]*255),'fringe_mask':int(mask[966,513]*255),'gold_line_mask':int(mask[500,362]*255),'cloth_mask':int(mask[500,500]*255)}
assert checks['pole_mask']==checks['fringe_mask']==checks['gold_line_mask']==0
(out/'mask_checks.json').write_text(json.dumps(checks,indent=2))
