"""Bake right-arm contact corrections into separate clips; preserve source animations."""
import unreal as u,json,math,itertools,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Boss'
cfg=json.loads((P/'Scripts/CaveTrollGrip.json').read_text(encoding='utf8'))
E=u.EditorAssetLibrary;root='/Game/Enemies/CaveTroll';report={'clips':[]}
# Smooth clearance around rapid wrist reversals; units are model cm and source seconds.
bumps={'AttackSwingLow01':[(2.0083,.22,80.),(2.6917,.2,35.)],
       'AttackSwingDoubleLow01':[(1.8875,.22,80.),(2.6417,.2,40.),(3.1583,.25,70.)],
       'AttackSwingTurnAroundSmash':[(1.7458,.12,20.)],
       'Attack3SwingCombo':[(1.0,.35,100.)]}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def length(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/max(length(a),1e-9))
def xyz(v):return (v.x,v.y,v.z)
def inv(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
def rotate(q,p):
    v=q*u.Quat(*p,0.)*inv(q);return xyz(v)
def fromto(a,b):
    a=unit(a);b=unit(b);v=cross(a,b);w=1+dot(a,b)
    if w<1e-7:v=unit(cross(a,(0,0,1) if abs(a[2])<.9 else (0,1,0)));w=0
    size=math.sqrt(dot(v,v)+w*w);return u.Quat(*(mul(v,1/size)),w/size)
def fraction(q,t):
    if q.w<0:q=u.Quat(-q.x,-q.y,-q.z,-q.w)
    angle=math.acos(max(-1,min(1,q.w)));s=math.sin(angle)
    if abs(s)<1e-8:return u.Quat(0,0,0,1)
    f=math.sin(angle*t)/s;return u.Quat(q.x*f,q.y*f,q.z*f,math.cos(angle*t))
mesh=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll')
probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(mesh)
all_bones=[str(probe.get_bone_name(i)) for i in range(probe.get_num_bones())]
chain=[];bone='hand_r'
while bone!='None':chain.append(bone);bone=str(probe.get_parent_bone(bone))
chain.reverse()
club=u.StaticMeshComponent();club.set_static_mesh(u.load_asset('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR'))
lo,hi=club.get_local_bounds()
grip=u.Transform(location=u.Vector(*cfg['location']),rotation=u.Rotator(**cfg['rotation']),scale=u.Vector(cfg['scale'],cfg['scale'],cfg['scale']))
vertices=[xyz(u.MathLibrary.transform_location(grip,u.Vector(*v))) for v in itertools.product(*[(getattr(lo,a),getattr(hi,a)) for a in ['x','y','z']])]
axis=rotate(grip.rotation,(0,0,1));floor=cfg['floor_clearance_cm']
def pose(anim,t):
    local={b:u.AnimationLibrary.get_bone_pose_for_time(anim,b,t,False) for b in chain};world={};p=(0,0,0);q=u.Quat(0,0,0,1)
    for b in chain:
        v=local[b];assert max(abs(x-1) for x in xyz(v.scale3d))<.001
        p=add(p,rotate(q,xyz(v.translation)));q=q*v.rotation;world[b]=(p,q)
    return local,world
try:
    for suffix in ['Idle','IdleRoar01','AttackSwingLow01','AttackPowerStomp01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','Attack3SwingCombo','CriticalHitKneelStart','CriticalHitKneelEnd']:
        source=u.load_asset(root+'/Animations/A_CT_'+suffix)
        path=root+'/Boss/Contact/A_CT_'+suffix+'_Grip'
        clip=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
        frames=round(source.get_play_length()*60);tracks={b:[[],[],[]] for b in all_bones};changed=0;peaklift=0;lowbefore=1e9
        for frame in range(frames+1):
            floor=cfg['floor_clearance_cm']
            for center,width,height in bumps.get(suffix,[]):
                floor+=height*math.exp(-((frame/60-center)/width)**2)
            if suffix=='AttackSwingSmashDown01':
                bump=cfg['smash_transition_clearance'];floor+=bump['extra_cm']*math.exp(-((frame/60-bump['time_seconds'])/bump['width_seconds'])**2)
            local,w=pose(source,frame/60);hp,hq=w['hand_r'];sp,sq=w['upperarm_r'];ep,eq=w['lowerarm_r']
            def bottom(q,p):return p[2]+min(rotate(q,v)[2] for v in vertices)
            low=bottom(hq,hp);lowbefore=min(lowbefore,low)
            if low<floor:
                direction=rotate(hq,axis);horizontal=unit(rotate(w['root'][1],(0,1,0)))
                delta=fromto(direction,horizontal)
                newq=delta*hq
                if bottom(newq,hp)>=floor:
                    lower=0.;upper=1.
                    for _ in range(18):
                        mid=(lower+upper)/2
                        if bottom(fraction(delta,mid)*hq,hp)<floor:lower=mid
                        else:upper=mid
                    newq=fraction(delta,upper)*hq
                lift=max(0.,floor-bottom(newq,hp));goal=add(hp,(0,0,lift));peaklift=max(peaklift,lift)
                # Keep the large club and bent forearm outside the face/torso.
                outward=rotate(w['root'][1],(-1,0,0));anchor=add(sp,add(mul(outward,cfg['arm_contact_outward_cm']),mul(horizontal,cfg['arm_contact_forward_cm'])))
                weight=min(1.,lift/cfg['arm_contact_blend_lift_cm'])
                goal=(goal[0]*(1-weight)+anchor[0]*weight,goal[1]*(1-weight)+anchor[1]*weight,goal[2])
                L1=length(sub(ep,sp));L2=length(sub(hp,ep));v=sub(goal,sp)
                radius=math.sqrt(max(.01,(L1+L2-.01)**2-v[2]**2));flat=math.hypot(v[0],v[1])
                if flat>radius:v=(v[0]*radius/flat,v[1]*radius/flat,v[2]);goal=add(sp,v)
                # Unequal arm lengths also impose an inner unreachable sphere.
                inner=abs(L1-L2)+.01
                if length(v)<inner:
                    minflat=math.sqrt(max(.01,inner*inner-v[2]*v[2]));flat=math.hypot(v[0],v[1])
                    direction2=unit((v[0],v[1],0)) if flat>.001 else outward
                    v=(direction2[0]*minflat,direction2[1]*minflat,v[2]);goal=add(sp,v)
                d=length(v);forward=unit(v)
                bend=unit(sub(outward,mul(forward,dot(outward,forward))))
                x=(L1*L1-L2*L2+d*d)/(2*d);height=math.sqrt(max(0,L1*L1-x*x));elbow=add(add(sp,mul(forward,x)),mul(bend,height))
                uq=fromto(sub(ep,sp),sub(elbow,sp))*sq
                lq=fromto(sub(hp,ep),sub(goal,elbow))*eq
                parent=w[str(probe.get_parent_bone('upperarm_r'))][1]
                local['upperarm_r'].rotation=inv(parent)*uq
                local['lowerarm_r'].rotation=inv(uq)*lq
                local['hand_r'].rotation=inv(lq)*newq
                changed+=1
            for b,(positions,rotations,scales) in tracks.items():
                v=local[b] if b in local else u.AnimationLibrary.get_bone_pose_for_time(source,b,frame/60,False)
                positions.append(v.translation);rotations.append(v.rotation);scales.append(v.scale3d)
        ctl=clip.controller;ctl.open_bracket('Calibrate Cave Troll weapon ground contact')
        ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
        for b,values in tracks.items():ctl.add_bone_curve(b);assert ctl.set_bone_track_keys(b,*values)
        ctl.close_bracket();assert E.save_loaded_asset(clip,False)
        minimum=1e9;mintime=0
        for sample in range(frames*4+1):
            _,w=pose(clip,sample/240);p,q=w['hand_r'];height=p[2]+min(rotate(q,v)[2] for v in vertices)
            if height<minimum:minimum=height;mintime=sample/240
        report['clips'].append({'path':path,'changed_frames':changed,'frames':frames+1,'max_wrist_lift_cm':peaklift,'before_bounds_min_cm':lowbefore,'after_bounds_min_240fps_cm':minimum,'minimum_time':mintime})
    report['status']='passed'
except Exception:report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'boss_contact_authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')

