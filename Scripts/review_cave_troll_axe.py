"""Preview original axe and independently configured grip; no map/BP save."""
from pathlib import Path
import unreal as u,json
P=Path(u.Paths.project_dir()).resolve();p=P/'Scripts/review_cave_troll_repair.py'
q=u.MathLibrary.conv_rotator_to_quaternion(u.Rotator(pitch=-4.411262531072261,yaw=1.8097421177538473,roll=5.9795126147712745))*u.Quat(-2**-.5,0,0,2**-.5)
point=u.Vector(-1,55,0);pos=u.Vector(-27,18,0)-u.MathLibrary.quat_rotate_vector(q,point);rot=u.MathLibrary.quat_rotator(q)
g=dict(location=[pos.x,pos.y,pos.z],rotation=dict(pitch=rot.pitch,yaw=rot.yaw,roll=rot.roll),scale=1.,model_grip_point=[-1,55,0],palm_center=[-27,18,0])
(P/'Saved/TrollGolemImport/Axe/candidate.json').write_text(json.dumps(g,indent=2),encoding='utf8')
s=p.read_text(encoding='utf8').replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/Axe'")
s=s.replace('   b.mesh.play_animation(clip,False);',"   g=json.loads((Path(u.Paths.project_saved_dir())/'TrollGolemImport/Axe/candidate.json').read_text())\n   club.set_static_mesh(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe'))\n   club.set_material(0,u.load_asset('/Game/Enemies/CaveTroll/Boss/Repair/M_CaveTrollStoneAxe'))\n   club.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)\n   b.mesh.play_animation(clip,False);")
s=s.replace('   pos=target+offset;',"   if 'other' in kind:offset=b.get_actor_forward_vector()*-320+b.get_actor_right_vector()*280+u.Vector(0,0,80)\n   pos=target+offset;")
shots=[('AxeRawIdle','raw','Idle',1.),('AxeGrip','raw_close','Idle',1.),('AxeGripOther','raw_close_other','Idle',1.),('AxeRawKneel','raw','CriticalHitKneelLoop',1.),('AxeRawGetup','raw','CriticalHitKneelEnd',2.55),('AxeRawSmash','raw','AttackSwingSmashDown01',1.93)]
exec(compile(s,str(p),'exec'),{'review_shots':shots})
