"""Read-only EXR pixel audit (ZIP scanline, native UE export)."""
import struct,zlib,sys
from pathlib import Path
sys.path.insert(0,str(Path('Saved/BannerPython').resolve()))
import numpy as np
f=open('Saved/PoisonBakeReview/atlas.exr','rb');f.read(8)
def string():
    out=b''
    while True:
        c=f.read(1)
        if c==b'\0':return out
        if not c:raise EOFError()
        out+=c
attrs={}
while True:
    name=string()
    if not name:break
    typ=string();size=struct.unpack('<I',f.read(4))[0];attrs[name]=f.read(size)
print({k:v for k,v in attrs.items() if k in [b'compression',b'channels',b'dataWindow']})
x0,y0,x1,y1=struct.unpack('<4i',attrs[b'dataWindow']);w=x1-x0+1;h=y1-y0+1
assert attrs[b'compression']==b'\x03'
offsets=struct.unpack('<'+'Q'*((h+15)//16),f.read(8*((h+15)//16)))
array=np.zeros((h,w,4),np.float32)
for off in offsets:
    f.seek(off);y,n=struct.unpack('<iI',f.read(8));packed=f.read(n);rows=min(16,h-y)
    raw=zlib.decompress(packed)
    a=np.frombuffer(raw,dtype=np.uint8).copy()
    # ZIP predictor, then de-interleave byte halves.
    a=(np.cumsum(a.astype(np.int64))-np.arange(len(a))*128).astype(np.uint8)
    b=np.empty_like(a);half=(len(a)+1)//2;b[::2]=a[:half];b[1::2]=a[half:]
    pixels=np.frombuffer(b.tobytes(),dtype='<f2').reshape(rows,4,w).transpose(0,2,1)
    array[y:y+rows]=pixels
print('channel min',array.min((0,1)),'max',array.max((0,1)),'std',array.std((0,1)))
print('frame change',np.abs(array[:256,:256]-array[256:512,:256]).mean())
for i in [0,8,32,63]:
    tile=array[i//8*256:(i//8+1)*256,i%8*256:(i%8+1)*256]
    ys,xs=np.where(tile[:,:,0]<.9)
    print('frame',i,'bbox', (int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(xs) else None,'centroid', (float(xs.mean()),float(ys.mean())) if len(xs) else None)
