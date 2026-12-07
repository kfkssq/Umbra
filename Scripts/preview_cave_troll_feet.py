import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
skin=json.loads((P/'Saved/TrollGolemImport/SkinAudit/geometry.json').read_text());byindex={b['index']:b for b in skin['bones']}
vertices_by_side={}
for side in ['r','l']:
 indices={b['index'] for b in skin['bones'] if b['name'] in ['foot_'+side,'ball_'+side]};prepared=[]
 for v in skin['vertices']:
  if sum(weight for index,weight in v['w'] if index in indices)<=.9:continue
  weights=[]
  for index,weight in v['w']:
   bone=byindex[index];ref=bone['world'];q=u.Quat(*ref['q']);inverse=u.Quat(-q.x,-q.y,-q.z,q.w)
   local=u.MathLibrary.quat_rotate_vector(inverse,u.Vector(*v['p'])-u.Vector(*ref['p']));weights.append((bone['name'],local,weight))
  prepared.append(weights)
 vertices_by_side[side]=prepared
def measure_feet(mesh):
 names={name for verts in vertices_by_side.values() for weights in verts for name,_,_ in weights};transforms={name:mesh.get_socket_transform(name,u.RelativeTransformSpace.RTS_WORLD) for name in names}
 return {side:min(sum(u.MathLibrary.transform_location(transforms[name],point).z*weight for name,point,weight in weights) for weights in verts) for side,verts in vertices_by_side.items()}
s=(P/'Scripts/review_cave_troll_repair.py').read_text().replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/FootReview'").replace("'TrollGolemImport/Repair/authoring.json'","'TrollGolemImport/FootReview/authoring.json'")
s=s.replace('   b.mesh.play_animation(clip,False);',"   g=json.loads((Path(u.Paths.project_dir())/'Scripts/CaveTrollPlayable.json').read_text())['grip']\n   club.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)\n   b.mesh.play_animation(clip,False);")
s=s.replace('   pos=target+offset;',"   if 'feet' in kind:target=(b.mesh.get_socket_location('foot_l')+b.mesh.get_socket_location('foot_r'))*.5;offset=b.get_actor_forward_vector()*750+b.get_actor_right_vector()*350+u.Vector(0,0,100)\n   pos=target+offset;")
shots=[('IdleFeet','repair_feet','Idle',1.),('KneelFeet','repair_feet','CriticalHitKneelLoop',1.),('KneelOriginal','repair','CriticalHitKneelLoop',1.),('KneelStart','repair','CriticalHitKneelStart',1.1),('GetupFeet','repair_feet','CriticalHitKneelEnd',1.7)]
s=s.replace('  u.RenderingLibrary.export_render_target',"  foot_z=measure_feet(b.mesh);report.setdefault('feet_world_cm',{})[label]=foot_z\n  assert all(-.5<foot_z[side]<2.5 for side in (['r','l'] if suffix=='Idle' else ['l'])),(label,foot_z)\n  u.RenderingLibrary.export_render_target")
exec(compile(s,'foot_preview','exec'),{'review_shots':shots,'measure_feet':measure_feet})
