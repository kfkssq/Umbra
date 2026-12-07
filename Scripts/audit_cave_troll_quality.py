"""Read-only animation quality audit. Does not alter or save Unreal assets."""
import unreal as u,math,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/Boss'
report={'clips':[]}
def angle(a,b):
 dot=abs(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w)
 return math.degrees(2*math.acos(min(1.,max(0.,dot))))
def rot(a,b,t):return u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False).rotation
try:
 bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss')
 c=u.get_default_object(bp.generated_class());club=c.get_editor_property('club')
 lo,hi=club.get_local_bounds();scale=club.get_relative_transform().scale3d
 report['club']={'local_bounds_cm':str(hi-lo),'relative_scale':str(scale),'boss_mesh_scale':str(c.mesh.get_relative_transform().scale3d),'attachment':str(club.get_attach_socket_name())}
 suffixes=['Idle','MoveWalkForward','IdleRoar01','AttackSwingLow01','AttackSwingSmashDown01','AttackPowerStomp01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','Attack3SwingCombo','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']
 bones=['upperarm_r','lowerarm_r','hand_r']
 for s in suffixes:
  original=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+s)
  final=u.load_asset('/Game/Enemies/CaveTroll/Boss/Animations/A_Combat_'+s)
  row={'clip':s,'duration':final.get_play_length(),'bones':{}}
  for bone in bones:
   previous=None;raw_previous=None;peak_step=(0.,0.);raw_step=(0.,0.);peak_difference=(0.,0.)
   for i in range(round(final.get_play_length()*60)+1):
    t=min(i/60,final.get_play_length());q=rot(final,bone,t);raw=rot(original,bone,t)
    diff=angle(q,raw)
    if diff>peak_difference[0]:peak_difference=(diff,t)
    if previous:
     d=angle(q,previous);r=angle(raw,raw_previous)
     if d>peak_step[0]:peak_step=(d,t)
     if r>raw_step[0]:raw_step=(r,t)
    previous=q;raw_previous=raw
   row['bones'][bone]={'max_change_from_retarget_deg_time':peak_difference,'max_step_60hz_deg_time':peak_step,'retarget_max_step_60hz_deg_time':raw_step,'loop_seam_deg':angle(rot(final,bone,0),rot(final,bone,final.get_play_length()))}
  report['clips'].append(row)
 report['kneel_seams']=[]
 for a,b in [('CriticalHitKneelStart','CriticalHitKneelLoop'),('CriticalHitKneelLoop','CriticalHitKneelEnd')]:
  aa=u.load_asset('/Game/Enemies/CaveTroll/Boss/Animations/A_Combat_'+a);bb=u.load_asset('/Game/Enemies/CaveTroll/Boss/Animations/A_Combat_'+b)
  report['kneel_seams'].append({'from':a,'to':b,'local_rotation_gap_deg':{bone:angle(rot(aa,bone,aa.get_play_length()),rot(bb,bone,0)) for bone in bones}})
 report['turn_clips']=[p for p in u.EditorAssetLibrary.list_assets('/Game/Enemies/CaveTroll/Animations',True,False) if '/A_CT_MoveTurn' in p]
 report['result']='passed'
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'quality-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
