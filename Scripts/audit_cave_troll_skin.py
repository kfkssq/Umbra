"""Read skeletal geometry and weights into transient data; never mutate source assets."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/SkinAudit';out.mkdir(parents=True,exist_ok=True)
report={}
def vec(v):return [v.x,v.y,v.z]
def tf(t):return dict(p=vec(t.translation),q=[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w],s=vec(t.scale3d))
try:
 mesh=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll');dm=u.DynamicMesh()
 copied=u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(mesh,dm,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
 report['copy_result']=str(copied[-1]);assert 'SUCCESS' in str(copied[-1])
 probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(mesh);names=[str(probe.get_bone_name(i)) for i in range(probe.get_num_bones())]
 bones=[]
 for name in names:
  result=u.GeometryScript_BoneWeights.get_bone_info(dm,name);info=result[-1];assert result[-2],name
  bones.append(dict(name=name,index=info.index,parent=info.parent_index,local=tf(info.local_transform),world=tf(info.world_transform),vertices=0,weight_sum=0.,max_weight=0.))
 byindex={b['index']:b for b in bones};vertices=[]
 for i in range(u.GeometryScript_MeshQueries.get_num_vertex_i_ds(dm)):
  p,valid=u.GeometryScript_MeshQueries.get_vertex_position(dm,i)
  if not valid:continue
  _,weights,valid=u.GeometryScript_BoneWeights.get_vertex_bone_weights(dm,i);assert valid,i
  w=[]
  for item in weights:
   if item.weight<=.00001:continue
   b=byindex[item.bone_index];b['vertices']+=1;b['weight_sum']+=item.weight;b['max_weight']=max(b['max_weight'],item.weight);w.append([item.bone_index,item.weight])
  vertices.append(dict(id=i,p=vec(p),w=w))
 report.update(result='passed',bones=bones,vertex_count=len(vertices))
 report['poses']={}
 for suffix,t in [('Idle',1.),('AttackSwingSmashDown01',2.13),('CriticalHitKneelLoop',1.)]:
  anim=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+suffix)
  report['poses'][suffix]={name:tf(u.AnimationLibrary.get_bone_pose_for_time(anim,name,t,False)) for name in names}
 import sys
 sys.path.insert(0,str(P/'Scripts'));from cave_troll_geometry import vertices as static_vertices
 report['weapons']={}
 for key,path in [('source','/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR'),('axe','/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe')]:
  points=[vec(v) for v in static_vertices(u.load_asset(path))]
  report['weapons'][key]=dict(points=points,lo=[min(p[j] for p in points) for j in range(3)],hi=[max(p[j] for p in points) for j in range(3)])
 (out/'geometry.json').write_text(json.dumps(dict(bones=bones,vertices=vertices)),encoding='utf8')
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
