"""Read-only pose comparison; no asset saves."""
import unreal as u,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneDiagnosis_20261207';out.mkdir(exist_ok=True)
opt=u.AnimPoseEvaluationOptions()
def pose(a,t):return u.AnimPoseExtensions.get_anim_pose_at_time(a,t,opt)
def xyz(p,n):
 v=u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD).translation
 return [v.x,v.y,v.z]
ps=u.get_default_object(u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
m=ps.survival_component.get_editor_property('dash_montage')
r={'current_montage':m.get_path_name(),'montage_length':m.get_play_length(),'blend_in':m.get_editor_property('blend_in').get_editor_property('blend_time'),'blend_out':m.get_editor_property('blend_out').get_editor_property('blend_time'),'definition':ps.initial_skill_slots[7].definition.get_path_name(),'clips':{}}
for name,path,idlepath in [
 ('rogue','/Game/Characters/Rogue/Animation/AirborneEvade/AS_RogueAirborneEvade','/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown'),
 ('source','/Game/Characters/Rogue/Animation/AS_SparrowEvade','/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown'),
 ('greystone','/Game/Skills/Survival/Animation/AS_Greystone_Evade_Weighted','/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Idle')]:
 a=u.load_asset(path);idle=u.load_asset(idlepath);ip=pose(idle,0.)
 floor=min(xyz(ip,n)[2] for n in ['foot_l','foot_r']);pelvis0=xyz(ip,'pelvis')[2]
 rows=[]
 for i in range(round(a.get_play_length()*60)+1):
  t=min(i/60.,a.get_play_length());p=pose(a,t);bones={n:xyz(p,n) for n in ['root','pelvis','head','foot_l','foot_r','hand_l','hand_r','ik_foot_l','ik_foot_r']}
  gap={side:math.dist(bones['foot_'+side],bones['ik_foot_'+side]) for side in ['l','r']}
  rows.append({'t':t,'lowest_foot_above_idle':min(bones[n][2] for n in ['foot_l','foot_r'])-floor,'pelvis_above_idle':bones['pelvis'][2]-pelvis0,'ik_foot_gap':gap,'bones':bones})
 r['clips'][name]={'path':path,'duration':a.get_play_length(),'floor_reference':floor,'max_lowest_foot':max(rows,key=lambda x:x['lowest_foot_above_idle']),'min_lowest_foot':min(rows,key=lambda x:x['lowest_foot_above_idle']),'max_pelvis':max(rows,key=lambda x:x['pelvis_above_idle']),'rows':rows}
(out/'poses.json').write_text(json.dumps(r,indent=2),encoding='utf8')
