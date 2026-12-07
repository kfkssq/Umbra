"""Read-only author/raw/current anatomical landmark audit; no asset changes."""
import unreal as u,json,math,sys
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Axe'
ns={};exec((P/'Scripts/author_cave_troll_repair.py').read_text(encoding='utf8').split('\ntry:\n')[0],ns)
def xyz(v):return [v.x,v.y,v.z]
def world(a,b,t,probe):
 names=[]
 while b!='None':names.append(b);b=str(probe.get_parent_bone(b))
 tf=u.Transform()
 for b in reversed(names):tf=u.MathLibrary.compose_transforms(u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False),tf)
 return tf
src=u.SkeletalMeshComponent();src.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/GiantGolem/Demo/Characters/MannequinUE4/Meshes/SKMannequin'))
dst=ns['probe'];r={'rows':[]}
bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
r['active_alert']=c.get_editor_property('alert_animation').get_path_name()
r['break_free_available']=u.EditorAssetLibrary.does_asset_exist('/Game/Enemies/CaveTroll/Animations/A_CT_ChainedBreakFree')
for suffix,times in [('IdleRoar01',[0.,1.,2.]),('CriticalHitKneelLoop',[1.]),('CriticalHitKneelEnd',[.5,1.5,2.55]),('AttackSwingSmashDown01',[1.93]),('AttackSwingDoubleLow01',[3.15])]:
 for time in times:
  row={'clip':suffix,'time':time}
  for kind,path,probe in [('author','/Game/Asset/GiantGolem/AnimSequence/UE4/GiantGolem',src),('raw','/Game/Enemies/CaveTroll/Animations/A_CT_',dst),('current','/Game/Enemies/CaveTroll/Boss/Repair/A_Repair_',dst)]:
   a=u.load_asset(path+suffix);t=min(time,a.get_play_length())
   b={name:world(a,name,t,probe).translation for name in ['pelvis','clavicle_r','upperarm_r','lowerarm_r','hand_r','foot_r','ball_r']}
   upper=b['upperarm_r']-b['lowerarm_r'];lower=b['hand_r']-b['lowerarm_r']
   cosine=(upper.x*lower.x+upper.y*lower.y+upper.z*lower.z)/(upper.length()*lower.length())
   row[kind]=dict(landmarks={n:xyz(v) for n,v in b.items()},upper_arm_length=upper.length(),forearm_length=lower.length(),elbow_interior_angle_deg=math.degrees(math.acos(max(-1,min(1,cosine)))))
   if kind!='author':
    hand=world(a,'hand_r',t,probe);row[kind]['weapon_min_model_cm']=ns['bottom'](ns['xyz'](hand.translation),hand.rotation)
  r['rows'].append(row)
r['result']='passed';(out/'proportion-audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
