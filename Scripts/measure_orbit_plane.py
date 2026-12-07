import math,json
from pathlib import Path
root=Path('Saved/SwordStorm');data=json.loads((root/'orbit-facing.json').read_text(encoding='utf-8'));axis=data['axis']
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return [x/math.sqrt(dot(a,a)) for x in a]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
x=norm(axis);y=norm(cross(x,[0,0,1]));z=cross(x,y)
v=[]
for line in (root/'TrailAudit/sword.obj').read_text().splitlines():
 if line.startswith('v '):
  a,b,c=map(float,line.split()[1:4]);v.append([a,c,b])
t=[dot(p,x) for p in v];lo,hi=min(t),max(t)
pts=[p for p,s in zip(v,t) if s>lo+.45*(hi-lo)]
uv=[(dot(p,y),dot(p,z)) for p in pts];mu=[sum(p[i] for p in uv)/len(uv) for i in (0,1)]
a=sum((p[0]-mu[0])**2 for p in uv)/len(uv);b=sum((p[0]-mu[0])*(p[1]-mu[1]) for p in uv)/len(uv);c=sum((p[1]-mu[1])**2 for p in uv)/len(uv)
theta=.5*math.atan2(2*b,a-c);normal=[-math.sin(theta)*y[i]+math.cos(theta)*z[i] for i in range(3)]
if normal[2]<0:normal=[-n for n in normal]
r=dict(axis=axis,normal=normal,blade_vertices=len(pts),covariance=[a,b,c]);(root/'orbit-plane.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
