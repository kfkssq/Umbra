import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;r={}
for s in ['Idle','CriticalHitKneelLoop','MoveTurnLeft45','MoveTurnRight45','MoveTurnLeft90','MoveTurnRight90','MoveTurn180','AttackSwingTurnAroundSmash']:
 a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+s)
 r[s]={'duration':a.get_play_length(),'poses':[]}
 for t in [0,a.get_play_length()/4,a.get_play_length()/2,a.get_play_length()*.75,a.get_play_length()]:
  r[s]['poses'].append({b:str(u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False)) for b in ['root','pelvis','upperarm_r','lowerarm_r','hand_r']})
c=u.StaticMeshComponent();c.set_static_mesh(u.load_asset('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR'));r['club_bounds']=str(c.get_local_bounds())
Path(u.Paths.project_saved_dir(),'TrollGolemImport/Repair/source-inspection.json').write_text(json.dumps(r,indent=2),encoding='utf8')
