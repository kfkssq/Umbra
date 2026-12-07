"""Promote approved B/C drag assets and graph blend; no new ground VFX binding."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;R=u.UmbraEnemyRecoveryEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill5PullProduction';out.mkdir(exist_ok=True)
report={'enemies':[]}
for kind,prefix,profile in [('DarkKnight','DK','DA_DarkKnightRecovery'),('Skeleton','SK','DA_SkeletonRecovery')]:
 root='/Game/Enemies/'+kind
 source=root+'/Review/Pull/A_'+prefix+'_DragSkill5Review'
 dest=root+'/Animation/Pull/A_'+prefix+'_DragBC'
 clip=u.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(source,dest)
 assert clip and E.save_loaded_asset(clip,False)
 data=u.load_asset(root+'/'+profile)
 data.set_editor_properties(dict(pull=clip,pull_hold_time=2.05,pull_blend_out_time=.4))
 assert E.save_loaded_asset(data,False)
 bp=u.load_asset(root+'/Animation/ABP_'+kind)
 assert R.configure_pull_control_blend(bp)
 for suffix in ['Normal','Elite']:
  enemy=u.load_asset(root+'/BP_'+('Knight' if prefix=='DK' else 'Skeleton')+suffix)
  actor=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(enemy.generated_class(),u.Vector(4000,4000,100))
  c=actor.get_component_by_class(u.UmbraEnemyControlComponent)
  assert c.recovery_profile==data
  u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(actor)
  report['enemies'].append(enemy.get_path_name())
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
d.set_editor_properties(dict(recovery_pull_speed=250.,recovery_pull_acceleration=450.))
assert E.save_loaded_asset(d,False)
report['timing']=d.recovery_vanish_time/d.play_rate
report['wind_candidates']=[]
for p in ['/Game/Asset/__AoeVFX/NS/NS_RangeDecal_Wind','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/Tornado/NS_Tornado_under','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/Explosion/NS_Explosion_Wind']:
 a=u.load_asset(p);assert isinstance(a,u.NiagaraSystem),p
 report['wind_candidates'].append({'path':p,'class':a.get_class().get_name(),'parameters':u.UmbraSkillEditorLibrary.audit_niagara_colors(a)})
(out/'assets.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
