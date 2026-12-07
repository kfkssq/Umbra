import unreal as u, json
from pathlib import Path
r=[]
base='/Game/ParagonGideon/Characters/Heroes/Gideon/Animations/'
for n in ['Idle_Relaxed','Turn_Left_90','Turn_Right_90','Turn_Left_180','Turn_Right_180']:
 a=u.load_asset(base+n)
 r.append(dict(name=n,length=a.sequence_length,additive=str(a.get_editor_property('additive_anim_type')),root_motion=a.get_editor_property('enable_root_motion'),lock=a.get_editor_property('force_root_lock'),notifies=[str(x) for x in u.AnimationLibrary.get_animation_notify_events(a)]))
Path(u.Paths.project_saved_dir(),'ServicePresentation','turn-inspection.json').write_text(json.dumps(r,indent=2))
u.SystemLibrary.quit_editor()
