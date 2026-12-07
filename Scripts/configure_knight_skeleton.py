"""Author approved four enemy variants and passive prototype formations in Unreal."""
import unreal as u,json,traceback
from pathlib import Path
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.UmbraEnemyRecoveryEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'KnightSkeleton';out.mkdir(exist_ok=True)
report={'assets':[],'formations':[]};root='/Game/Enemies/Skeleton';dk='/Game/Enemies/DarkKnight'
def load(p):
 a=u.load_asset(p);assert a,p
 return a
def save(a):
 assert E.save_loaded_asset(a,False)
 report['assets'].append(a.get_path_name())
def duplicate(src,p):return load(p) if E.does_asset_exist(p) else E.duplicate_asset(src,p)
def data(p,cls):
 if E.does_asset_exist(p):return load(p)
 f=u.DataAssetFactory();f.set_editor_property('data_asset_class',cls)
 folder,n=p.rsplit('/',1);return T.create_asset(n,folder,cls,f)
def bp(p,parent):
 if E.does_asset_exist(p):a=load(p)
 else:
  f=u.BlueprintFactory();f.set_editor_property('parent_class',parent);folder,n=p.rsplit('/',1);a=T.create_asset(n,folder,u.Blueprint,f)
 return a,u.get_default_object(a.generated_class())
def done(a):u.BlueprintEditorLibrary.compile_blueprint(a);save(a)
def run():
 profile=data(root+'/DA_SkeletonRecovery',u.UmbraEnemyRecoveryProfile)
 for prop,name,source,start,end,rate in [('knockdown','Knockdown','ExplosionFront',.75,3.5,1.8),('airborne','Airborne','ExplosionFront',1.05,1.5,1.),('landing','Landing','ExplosionFront',1.5,3.5,1.6),('downed','Downed','ExplosionFront',3.5,3.6,1.),('get_up','GetUp','ExplosionFront',8.,11.5,1.3),('knockback','Knockback','HeavyFront',.75,2.,1.)]:
  p=root+'/Animation/A_SK_'+name
  clip=load(p) if E.does_asset_exist(p) else L.bake_clip(load(root+'/Retarget/A_SK_'+source),p,start,end,rate)
  assert clip,name;profile.set_editor_property(prop,clip)
 save(profile)
 vendor='/Game/Asset/Undead_Knight';anim=vendor+'/Animation/Anim_Undead_Knight_Third_Person_'
 p=root+'/Animation/ABP_Skeleton'
 abp=load(p) if E.does_asset_exist(p) else L.create_recovery_anim_blueprint(load(anim+'Idle'),load(anim+'Run'),p)
 assert abp
 montages={}
 for name,seq in [('Attack',load(root+'/Retarget/A_SK_Attack')),('Hit',load(root+'/Animation/A_SK_Knockback')),('Death',load(anim+'Death'))]:
  p=root+'/Animation/AM_SK_'+name
  montages[name]=load(p) if E.does_asset_exist(p) else L.create_recovery_montage(seq,p,.35 if name=='Attack' else -1.,.6 if name=='Attack' else -1.)
  assert montages[name] and L.ensure_recovery_montage_section(montages[name])
 ability,ac=bp(root+'/GA_SkeletonStrike',u.UmbraEnemyBasicAttackAbility)
 source=u.get_default_object(load(dk+'/GA_DK_SoldierStrike').generated_class())
 for prop in ['damage_effect_class','damage_config','hit_radius']:ac.set_editor_property(prop,source.get_editor_property(prop))
 ac.set_editor_property('attack_montage',montages['Attack']);done(ability)
 actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 vendor_actor=actors.spawn_actor_from_class(load(vendor+'/Blueprint/SK_Undead_Knight_Cloth_Blueprint').generated_class(),u.Vector(0,0,-20000),transient=True)
 sword=next(c for c in vendor_actor.get_components_by_class(u.StaticMeshComponent) if str(c.get_name())=='Sword')
 weapon=sword.static_mesh;socket=sword.get_attach_socket_name();transform=sword.get_relative_transform()
 report['weapon']={'socket':str(socket),'transform':str(transform),'mesh':weapon.get_path_name()}
 assert str(socket)!='None','Vendor sword must attach to an actual bone'
 actors.destroy_actor(vendor_actor)
 base=load(dk+'/BP_Enemy_ARPGDarkKnight').generated_class();variants=[]
 for species,elite,label,hp,power,speed,cx,cy in [('Knight',False,'骑士',360.,12.,330.,1250,-825),('Knight',True,'精英骑士',900.,22.,280.,1250,-275),('Skeleton',False,'骷髅',260.,10.,360.,1250,275),('Skeleton',True,'精英骷髅',650.,18.,310.,1250,825)]:
  key=species+('Elite' if elite else 'Normal');folder=dk if species=='Knight' else root
  src=dk+'/Definitions/DA_Enemy_'+('Elite' if elite else 'Soldier')
  d=duplicate(src,folder+'/Definitions/DA_'+key)
  d.set_editor_properties(dict(display_name=label,toughness_layers=1 if elite else 0,toughness_life_per_layer=1.,attributes=u.UmbraEnemyAttributes(max_health=hp,attack_power=power,move_speed=speed,armor=10. if elite else 0.,health_regen=0.)))
  if species=='Skeleton':
   mesh=load(vendor+'/Mesh/SK_Undead_Knight')
   # Full source mesh includes the torso: retain it intact instead of hiding armor/body slots.
   appearance=u.UmbraEnemyAppearance(id=key,pose_mesh=mesh,parts=[],weapon=weapon,weapon_bone=socket,weapon_transform=transform)
   d.set_editor_properties(dict(recovery=profile,animation_class=abp.generated_class(),hit_montage=montages['Hit'],death_montage=montages['Death'],appearances=[appearance],attacks=[u.UmbraEnemyAttackOption(ability=ability.generated_class(),maximum_range=230.,cooldown=1.5 if elite else 1.2,weight=1.)]))
  save(d)
  b,c=bp(folder+'/BP_'+key,base);c.set_editor_properties(dict(definition=d,ai_behavior_enabled=False))
  c.get_component_by_class(u.CapsuleComponent).set_editor_property('relative_scale3d',u.Vector(1.2,1.2,1.2) if elite else u.Vector(1,1,1));done(b)
  variants.append((key,b,cx,cy,elite))
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype')
 existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
 for key,b,cx,cy,elite in variants:
  labels=[]
  for row in range(3):
   for col in range(3):
    label='Formation_'+key+'_R'+str(row+1)+'C'+str(col+1)
    a=existing.get(label)
    if a:assert a.get_class()==b.generated_class(),label
    else:a=actors.spawn_actor_from_class(b.generated_class(),u.Vector(cx+(row-1)*160,cy+(col-1)*160,110 if elite else 92))
    a.set_actor_label(label);a.set_folder_path('Testing/EnemyFormations/'+key)
    a.set_actor_scale3d(u.Vector(1.2,1.2,1.2) if elite else u.Vector(1,1,1))
    a.set_editor_properties(dict(ai_behavior_enabled=False,appearance_seed=row*3+col+101));labels.append(label)
  report['formations'].append({'kind':key,'count':len(labels),'center':[cx,cy],'ai':False,'scale':1.2 if elite else 1.})
 assert level.save_current_level();report['result']='passed'
try:run()
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

