"""Read-only pull animation inventory. Does not author or save assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview';out.mkdir(exist_ok=True)
report={'enemies':[],'animations':[]}
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def path(o):return o.get_path_name() if o else None
for name,folder in [('KnightNormal','DarkKnight'),('KnightElite','DarkKnight'),('SkeletonNormal','Skeleton'),('SkeletonElite','Skeleton')]:
    bp=u.load_asset('/Game/Enemies/'+folder+'/BP_'+name);assert bp
    cdo=actors.spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,-20000),transient=True)
    assert cdo
    mesh=cdo.get_editor_property('mesh')
    sk=mesh.get_editor_property('skeletal_mesh_asset');control=cdo.get_editor_property('crowd_control')
    report['enemies'].append(dict(name=name,mesh=path(sk),skeleton=path(sk.get_editor_property('skeleton')),
        anim_class=path(mesh.get_editor_property('anim_class')),recovery=path(control.get_editor_property('recovery_profile'))))
    actors.destroy_actor(cdo)
roots=['/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations','/Game/Asset/Undead_Knight/Animation','/Game/Enemies/DarkKnight','/Game/Enemies/Skeleton']
for root in roots:
    for asset_path in u.EditorAssetLibrary.list_assets(root,recursive=True,include_folder=False):
        name=asset_path.rsplit('/',1)[-1].lower()
        if not any(key in name for key in ('walk','run','idle','hit','recoil','stagger','stun')):continue
        a=u.load_asset(asset_path)
        if not isinstance(a,u.AnimSequence):continue
        report['animations'].append(dict(asset=path(a),skeleton=path(a.get_editor_property('skeleton')),
            seconds=a.get_play_length(),additive=str(a.get_editor_property('additive_anim_type')),
            root_motion=a.get_editor_property('enable_root_motion')))
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');assert d
report['skill']={k:d.get_editor_property(k) for k in ['recovery_pull_speed','recovery_pull_acceleration','recovery_pull_duration','recovery_pull_radius','recovery_pull_stop_radius']}
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('RECOVERY_PULL_AUDIT_OK')
