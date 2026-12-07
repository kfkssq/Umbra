import unreal as u,json,traceback
from pathlib import Path
r={}
try:
 mesh=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll')
 a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_CriticalHitKneelLoop')
 opt=u.AnimPoseEvaluationOptions(optional_skeletal_mesh=mesh)
 p=u.AnimPoseExtensions.get_anim_pose_at_time(a,1.,opt)
 r['api']=str(u.AnimPoseExtensions.get_anim_pose_at_time.__doc__)
 r['bones']={b:{'skeleton':str(u.AnimationLibrary.get_bone_pose_for_time(a,b,1.,False)),'mesh':str(u.AnimPoseExtensions.get_bone_pose(p,b,u.AnimPoseSpaces.LOCAL))} for b in ['root','pelvis','upperarm_r','lowerarm_r','hand_r']}
 r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc())
Path(u.Paths.project_saved_dir(),'TrollGolemImport/Repair/pose-space.json').write_text(json.dumps(r,indent=2),encoding='utf8')
