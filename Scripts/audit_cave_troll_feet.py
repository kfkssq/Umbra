"""Read actual skinned foot surfaces and active actor placement; no asset edits."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
out=P/'Saved/TrollGolemImport/FootReview';out.mkdir(parents=True,exist_ok=True);report={'clips':[]}
try:
 selected={}
 for side in ['r','l']:
  indices={b['index'] for b in skin['bones'] if b['name'] in ['foot_'+side,'ball_'+side]}
  selected[side]=[v for v in skin['vertices'] if sum(weight for index,weight in v['w'] if index in indices)>.9]
 sole_vertices={side:[[(skin_bones[index]['name'],rotate(inv(u.Quat(*skin_bones[index]['world']['q'])),sub(v['p'],skin_bones[index]['world']['p'])),weight) for index,weight in v['w']] for v in verts] for side,verts in selected.items()}
 def soles(local):
  w=compose(local);result={}
  for side,verts in sole_vertices.items():
   zs=[]
   for v in verts:
    z=0.
    for name,bp,weight in v:
     p,q=w[name];z+=(p[2]+rotate(q,bp)[2])*weight
    zs.append(z)
   result[side]=min(zs)
  return result
 for suffix in ['Idle','MoveWalkForward','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
  path=(root+'/Animations/A_CT_' if suffix in ['CriticalHitKneelStart','CriticalHitKneelLoop'] else root+'/Boss/Playable/A_Playable_')+suffix
  a=u.load_asset(path);samples=[]
  for i in range(round(a.get_play_length()*10)+1):
   t=min(i/10,a.get_play_length());local=original(a,t);samples.append(dict(t=t,sole=soles(local),root=xyz(u.AnimationLibrary.get_bone_pose_for_time(a,'root',t,False).translation)))
  report['clips'].append(dict(suffix=suffix,path=path,samples=samples))
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype')
 b=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss))
 report.update(result='passed',actor_z=b.get_actor_location().z,mesh_location=xyz(b.mesh.get_editor_property('relative_location')),mesh_scale=xyz(b.mesh.get_editor_property('relative_scale3d')),capsule_half_height=b.capsule_component.get_scaled_capsule_half_height())
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')

