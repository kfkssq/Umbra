"""Original 3D coin source in centimeters; no third-party source assets."""
from pathlib import Path
import math

out = Path(__file__).resolve().parents[1] / 'SourceAssets' / 'UmbraCoin'
out.mkdir(parents=True, exist_ok=True)
vertices, faces = [], []

def ring(radius, z, count=96):
    ids = []
    for i in range(count):
        a = 2 * math.pi * i / count
        vertices.append((radius*math.cos(a), radius*math.sin(a), z))
        ids.append(len(vertices))
    return ids

# Beveled edge and raised rim, diameter 28 cm for top-down readability.
rings = [ring(r,z) for r,z in [(0.1,-1.3),(12.8,-1.3),(14,-0.65),(14,0.65),
                              (12.8,1.5),(11.6,1.5),(11.1,0.9),(0.1,0.9)]]
for a,b in zip(rings,rings[1:]):
    for i in range(96):
        j=(i+1)%96
        faces.extend([(a[i],a[j],b[j]),(a[i],b[j],b[i])])
faces.append(tuple(reversed(rings[0])))
faces.append(tuple(rings[-1]))

def prism(points, bottom, top):
    base=len(vertices)+1; n=len(points)
    vertices.extend((x,y,z) for z in (bottom,top) for x,y in points)
    faces.append(tuple(base+i for i in reversed(range(n))))
    faces.append(tuple(base+n+i for i in range(n)))
    for i in range(n):
        j=(i+1)%n
        faces.append((base+i,base+j,base+n+j,base+n+i))

# Raised central diamond and four small runic rays.
prism([(0,-7),(4.5,0),(0,7),(-4.5,0)],0.85,1.8)
prism([(0,-4),(1.6,0),(0,4),(-1.6,0)],1.8,2.25)
for i in range(32):
    a=2*math.pi*i/32
    points=[]
    for r,t in [(9.6,-.028),(10.6,-.028),(10.6,.028),(9.6,.028)]:
        points.append((r*math.cos(a+t),r*math.sin(a+t)))
    prism(points,.88,1.3)

text=['# Umbra original minted coin; units cm', 'o UmbraCoin']
text += ['v %.6f %.6f %.6f'%v for v in vertices]
text += ['vt %.6f %.6f'%((v[0]+14)/28,(v[1]+14)/28) for v in vertices]
text += ['f '+' '.join(f'{i}/{i}' for i in f) for f in faces]
(out/'SM_UmbraCoin.obj').write_text('\n'.join(text)+'\n',encoding='ascii')
print(out/'SM_UmbraCoin.obj')
