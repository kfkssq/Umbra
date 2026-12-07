"""Transient PIE review of heel/forefoot contact; never saves the review world."""
import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
src=(P/'Scripts/author_cave_troll_flatfeet.py').read_text(encoding='utf-8-sig')
exec(compile(src[:src.index('\ntry:\n')],'flat_helpers','exec'),ns)
groups=ns['groups']
head_vertices=[v for v in ns['mesh_vertices'](ns['weapon']) if v.y<-40]
def measure_head(club):return min(u.MathLibrary.transform_location(club.get_world_transform(),v).z for v in head_vertices)
def measure(mesh):
 names={name for zones in groups.values() for verts in zones.values() for vertex in verts for name,_,_ in vertex}
 transforms={name:mesh.get_socket_transform(name,u.RelativeTransformSpace.RTS_WORLD) for name in names}
 return {side:{zone:min(sum(u.MathLibrary.transform_location(transforms[name],u.Vector(*p)).z*weight for name,p,weight in vertex) for vertex in verts) for zone,verts in zones.items()} for side,zones in groups.items()}
out=P/'Saved/TrollGolemImport/FlatContact'
manifest=json.loads((out/'feet.json').read_text())
axe=json.loads((out/'axe-tip.json').read_text())
if axe['result']=='authored_pending_review':manifest['clips'].append(dict(suffix='AxeTip',path=axe['path']))
manifest['clips'].append(dict(suffix='KneelCurrent',path='/Game/Enemies/CaveTroll/Boss/FootContact/A_Foot_CriticalHitKneelLoop'))
chain=json.loads((out/'axe-chain.json').read_text()) if (out/'axe-chain.json').exists() else {}
verification={}
if chain.get('result')=='authored_pending_review':
 manifest['clips'].extend(chain['clips'])
 for row in chain['clips']:
  clip=u.load_asset(row['path']);source=u.load_asset(row['source']);samples=[];baseline=[]
  for i in range(round(clip.get_play_length()*60)+1):
   t=min(i/60,clip.get_play_length())
   for asset,values in [(clip,samples),(source,baseline)]:
    q=u.AnimationLibrary.get_bone_pose_for_time(asset,'hand_r',t,False).rotation
    values.append(ns['angle'](ns['normal'](q*ns['inv'](u.Quat(*ns['reference']['hand_r']['q'])))))
  verification[row['suffix']]=dict(wrist_max=max(samples),source_wrist_max=max(baseline),first_08s_wrist_max=max(samples[:49]))
(out/'authoring.json').write_text(json.dumps(manifest))
s=(P/'Scripts/review_cave_troll_repair.py').read_text().replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/FlatContact'").replace("'TrollGolemImport/Repair/authoring.json'","'TrollGolemImport/FlatContact/authoring.json'")
s=s.replace("report={'shots':[]}","report={'shots':[],'wrist_verification':verification}")
s=s.replace('   b.mesh.play_animation(clip,False);',"   g=json.loads((Path(u.Paths.project_dir())/'Scripts/CaveTrollPlayable.json').read_text())['grip']\n   club.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)\n   b.mesh.play_animation(clip,False);")
s=s.replace('   pos=target+offset;',"   if 'feet' in kind:target=(b.mesh.get_socket_location('foot_l')+b.mesh.get_socket_location('foot_r'))*.5;offset=b.get_actor_forward_vector()*650+b.get_actor_right_vector()*400+u.Vector(0,0,60)\n   pos=target+offset;")
s=s.replace('  u.RenderingLibrary.export_render_target',"  report.setdefault('feet_world_cm',{})[label]=measure(b.mesh)\n  report.setdefault('axe_head_world_cm',{})[label]=measure_head(b.get_editor_property('club'))\n  u.RenderingLibrary.export_render_target")
shots=[('IdleFeet','repair_feet','Idle',1.),('Walk0','repair_feet','MoveWalkForward',0.),('Walk05','repair_feet','MoveWalkForward',.5),('Walk1','repair_feet','MoveWalkForward',1.),('Walk15','repair_feet','MoveWalkForward',1.5),('KneelCurrent','repair','KneelCurrent',1.)]
if axe['result']=='authored_pending_review':shots.extend([('AxeTip','repair','AxeTip',.5),('AxeTipSide','repair_side','AxeTip',.5)])
if chain.get('result')=='authored_pending_review':
 durations={r['suffix']:r['duration'] for r in chain['clips']}
 shots.extend([('KneelStartBlend','repair','CriticalHitKneelStart',durations['CriticalHitKneelStart']-.4),('KneelStartContact','repair','CriticalHitKneelStart',durations['CriticalHitKneelStart']),('KneelLoopContact','repair','CriticalHitKneelLoop',1.),('KneelLoopSide','repair_side','CriticalHitKneelLoop',1.),('KneelGetupInitial','repair','CriticalHitKneelEnd',0.),('KneelGetupBlend','repair','CriticalHitKneelEnd',.4),('KneelGetupReleased','repair','CriticalHitKneelEnd',.8)])
exec(compile(s,'flat_preview','exec'),{'review_shots':shots,'measure':measure,'measure_head':measure_head,'verification':verification})
