"""Read-only in-place weapon/foot trajectories for authoring hit windows."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Boss'
c=u.get_default_object(u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss').generated_class())
mesh=c.mesh;club=c.get_editor_property('club');lo,hi=club.get_local_bounds();grip=club.get_relative_transform()
def v(x):return [x.x,x.y,x.z]
def bone(anim,name,t):
 chain=[]
 while name!='None':chain.append(name);name=str(mesh.get_parent_bone(name))
 w=u.Transform()
 for b in reversed(chain):
  local=u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False)
  w=u.MathLibrary.compose_transforms(local,w)
 return w
report={}
for a in c.get_editor_property('attacks'):
 anim=a.animation;rows=[]
 tip=u.MathLibrary.transform_location(grip,u.Vector((lo.x+hi.x)/2,(lo.y+hi.y)/2,hi.z))
 for i in range(round(anim.get_play_length()*20)+1):
  t=min(i/20,anim.get_play_length());hand=bone(anim,'hand_r',t)
  p=u.MathLibrary.transform_location(hand,tip)
  foot=bone(anim,'foot_r',t).translation
  rows.append({'t':t,'tip':v(p),'foot':v(foot)})
 report[str(a.id)]=rows
(out/'motion.json').write_text(json.dumps(report),encoding='utf8')
