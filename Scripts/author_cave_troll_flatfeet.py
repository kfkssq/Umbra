"""Flatten heel/metatarsal/toe support surfaces; preserve swing phases and body motion."""
import unreal as u,json,math,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'contact_helpers','exec'),ns);globals().update({k:v for k,v in ns.items() if k not in ['P','ns','s','out','report']})
s=(P/'Scripts/author_cave_troll_feet.py').read_text();exec(compile(s[s.index('def solve_leg'):s.index('\ntry:\n')],'leg_helper','exec'),globals())
out=P/'Saved/TrollGolemImport/FlatContact';out.mkdir(parents=True,exist_ok=True);report={'clips':[]}
groups={};foot_axes={}
for side in ['r','l']:
 ids={b['index'] for b in skin['bones'] if b['name'] in ['foot_'+side,'ball_'+side]}
 foot=next(b for b in skin['bones'] if b['name']=='foot_'+side);ball=next(b for b in skin['bones'] if b['name']=='ball_'+side)
 direction=unit(sub(ball['world']['p'],foot['world']['p']));foot_axes[side]=rotate(inv(u.Quat(*foot['world']['q'])),direction)
 verts=[v for v in skin['vertices'] if sum(weight for index,weight in v['w'] if index in ids)>.9]
 projections=sorted(dot(sub(v['p'],foot['world']['p']),direction) for v in verts);lo,hi=projections[0],projections[-1]
 zones={'heel':[],'ball':[],'toe':[]}
 for v in verts:
  t=(dot(sub(v['p'],foot['world']['p']),direction)-lo)/(hi-lo)
  zone='heel' if t<.3 else ('toe' if t>.75 else 'ball');zones[zone].append(v)
 groups[side]={}
 for zone,verts in zones.items():
  floor=min(v['p'][2] for v in verts);verts=[v for v in verts if v['p'][2]<floor+6.]
  groups[side][zone]=[[(skin_bones[i]['name'],rotate(inv(u.Quat(*skin_bones[i]['world']['q'])),sub(v['p'],skin_bones[i]['world']['p'])),weight) for i,weight in v['w']] for v in verts]
parents={b:str(probe.get_parent_bone(b)) for b in bones}
def foot_world(local,side):
 w={}
 def get(b):
  if b in w:return w[b]
  p,q=get(parents[b]) if parents[b] in local else ((0,0,0),u.Quat(0,0,0,1))
  v=local[b];w[b]=(add(p,rotate(q,xyz(v.translation))),q*v.rotation);return w[b]
 for zone in groups[side].values():
  for vertex in zone:
   for name,_,_ in vertex:get(name)
 return w

def heights(local,side):
 w=foot_world(local,side);rows={}
 for name,(p,q) in w.items():
  x,y,z,t=q.x,q.y,q.z,q.w;rows[name]=(p[2],2*(x*z-y*t),2*(y*z+x*t),1-2*(x*x+y*y))
 def zvalue(vertex):
  value=0.
  for name,p,weight in vertex:
   z,a,b,c=rows[name];value+=(z+a*p[0]+b*p[1]+c*p[2])*weight
  return value
 return {zone:min(map(zvalue,verts)) for zone,verts in groups[side].items()}
def set_angles(local,raw,side,a,b):
 foot='foot_'+side;ball='ball_'+side;w=foot_world(raw,side);direction=rotate(w[foot][1],foot_axes[side]);axis=unit(cross(direction,(0,0,1)))
 parent=w['calf_'+side][1];fq=axis_quat(axis,a)*w[foot][1];local[foot].rotation=inv(parent)*fq
 local[ball].rotation=inv(fq)*axis_quat(axis,b)*fq*raw[ball].rotation
def smooth(v):v=max(0,min(1,v));return v*v*(3-2*v)
try:
 cfg=json.loads((P/'Scripts/CaveTrollPlayable.json').read_text());paths={r['suffix']:r['path'] for r in cfg['clips']}
 previous=json.loads((out/'feet.json').read_text()) if (out/'feet.json').exists() else {'clips':[]}
 for suffix in ['Idle','MoveWalkForward']:
  source_path=next((r['source'] for r in previous['clips'] if r['suffix']==suffix),paths[suffix])
  assert '/FlatContact/' not in source_path,'Never compound a correction on its own output'
  source=u.load_asset(source_path);frames=round(source.get_play_length()*60);raws=[{b:u.AnimationLibrary.get_bone_pose_for_time(source,b,min(i/60,source.get_play_length()),False) for b in bones} for i in range(frames+1)]
  weights={};angles={};before={side:[] for side in ['r','l']}
  for side in ['r','l']:
   positions=[compose(raw)['foot_'+side][0] for raw in raws];wa=[];parameters=[]
   for i,raw in enumerate(raws):
    h=heights(raw,side);before[side].append(h)
    if suffix=='Idle':weight=1.
    else:
     j0=max(0,i-1);j1=min(frames,i+1);vy=(positions[j1][1]-positions[j0][1])*60/max(1,j1-j0)
     weight=smooth((-vy-2)/12)*smooth((5-min(h.values()))/3)
    wa.append(weight);a,b=parameters[-1] if parameters else (0.,0.)
    local={k:u.Transform(location=v.translation,rotation=u.MathLibrary.quat_rotator(v.rotation),scale=v.scale3d) for k,v in raw.items()}
    def cost(a,b):
     set_angles(local,raw,side,a,b);h=heights(local,side)
     return (h['toe']-h['heel'])**2+(h['ball']-h['heel'])**2+.0005*(a*a+b*b)
    for step in [10,5,2,1,.5,.2]:
     for repeat in range(2):
      a=min([max(-30,min(30,a+d)) for d in [-step,0,step]],key=lambda v:cost(v,b))
      b=min([max(-35,min(35,b+d)) for d in [-step,0,step]],key=lambda v:cost(a,v))
    parameters.append((a,b))
   # Smooth contact weight, without flattening the airborne half of a stride.
   weights[side]=[sum(wa[(i+k)%frames if suffix!='Idle' else max(0,min(frames,i+k))]*math.exp(-.5*(k/2.)**2) for k in range(-5,6))/sum(math.exp(-.5*(k/2.)**2) for k in range(-5,6)) for i in range(frames+1)]
   angles[side]=[tuple(sum(parameters[(i+k)%frames][j]*math.exp(-.5*(k/1.5)**2) for k in range(-4,5))/sum(math.exp(-.5*(k/1.5)**2) for k in range(-4,5)) for j in [0,1]) for i in range(frames+1)]
  tracks={b:[[],[],[]] for b in bones};samples=[]
  for i,raw in enumerate(raws):
   local={k:u.Transform(location=v.translation,rotation=u.MathLibrary.quat_rotator(v.rotation),scale=v.scale3d) for k,v in raw.items()}
   sample={'t':i/60,'feet':{}}
   for side in ['r','l']:
    weight=weights[side][i];a,b=angles[side][i];set_angles(local,raw,side,a*weight,b*weight)
    h=heights(local,side);hp=compose(local)['foot_'+side][0];dz=(-.66-max(h['heel'],h['toe']))*weight
    if weight>.001:solve_leg(local,side,add(hp,(0,0,dz)))
    sample['feet'][side]=dict(weight=weight,angles=[a*weight,b*weight],before=before[side][i],after=heights(local,side))
   samples.append(sample)
   for bone,v in local.items():tracks[bone][0].append(v.translation);tracks[bone][1].append(v.rotation);tracks[bone][2].append(v.scale3d)
  path=root+'/Boss/FlatContact/A_Flat_'+suffix;asset=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
  ctl=asset.controller;ctl.open_bracket('Heel forefoot toe support correction');ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
  for bone,track in tracks.items():assert ctl.set_bone_track_keys(bone,*track)
  ctl.close_bracket();assert E.save_loaded_asset(asset,False)
  changed={stem+'_'+side for side in ['r','l'] for stem in ['thigh','calf','foot','ball']}
  for t in [0.,source.get_play_length()*.25,source.get_play_length()*.5,source.get_play_length()*.75,source.get_play_length()]:
   for bone in bones:
    if bone in changed:continue
    a=u.AnimationLibrary.get_bone_pose_for_time(asset,bone,t,False);v=u.AnimationLibrary.get_bone_pose_for_time(source,bone,t,False)
    assert (a.translation-v.translation).length()<.01 and angle(normal(a.rotation*inv(v.rotation)))<.05,(suffix,bone,'unrequested track changed')
  report['clips'].append(dict(suffix=suffix,path=path,source=source.get_path_name(),samples=samples))
 report['result']='authored_pending_review'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'feet.json').write_text(json.dumps(report,indent=2),encoding='utf8')

