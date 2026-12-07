"""Author the six-attack boss through UE; preserve vendor/preview assets and unrelated map actors."""
import unreal as u,json,traceback,shutil,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Boss';out.mkdir(parents=True,exist_ok=True)
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.UmbraEnemyRecoveryEditorLibrary
root='/Game/Enemies/CaveTroll/Boss';report={'clips':{},'assets':[]}
probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
bones=[str(probe.get_bone_name(i)) for i in range(probe.get_num_bones())]
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 assert E.save_loaded_asset(a,False),a.get_path_name()
 report['assets'].append(a.get_path_name())
def clip(s):
 p=root+'/Animations/A_Combat_'+s
 src='/Game/Enemies/CaveTroll/Animations/A_CT_'+s
 calibrated='/Game/Enemies/CaveTroll/Animations/Calibrated/A_CT_'+s+'_Grip'
 if E.does_asset_exist(calibrated):src=calibrated
 contact=root+'/Contact/A_CT_'+s+'_Grip'
 if E.does_asset_exist(contact):src=contact
 a=load(src)
 b=load(p) if E.does_asset_exist(p) else E.duplicate_asset(src,p)
 assert b,p
 frames=round(a.get_play_length()*60);ctl=b.controller
 ctl.open_bracket('Refresh in-place boss animation at 60 FPS')
 ctl.set_frame_rate(u.FrameRate(numerator=60,denominator=1));ctl.set_number_of_frames(u.FrameNumber(value=frames))
 for name in bones:
  poses=[u.AnimationLibrary.get_bone_pose_for_time(a,name,min(i/60,a.get_play_length()),False) for i in range(frames+1)]
  positions=[u.Vector() if name=='root' else pose.translation for pose in poses]
  rotations=[u.Quat(0,0,0,1) if name=='root' else pose.rotation for pose in poses]
  assert ctl.set_bone_track_keys(name,positions,rotations,[pose.scale3d for pose in poses])
 ctl.close_bracket();b.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));save(b)
 report['clips'][s]={'path':p,'duration':b.get_play_length()}
 return b
def run():
 # Once repair assets exist, never silently restore the rejected contact clips or oversized weapon.
 if E.does_asset_exist(root+'/Repair/A_Repair_Idle'):
  script=P/'Scripts/configure_cave_troll_repair.py'
  exec(compile(script.read_text(encoding='utf8'),str(script),'exec'),{})
  report['result']='passed';report['configuration']='repair';return
 idle=clip('Idle');walk=clip('MoveWalkForward')
 ap=root+'/ABP_CaveTrollCombat'
 abp=load(ap) if E.does_asset_exist(ap) else L.create_recovery_anim_blueprint(idle,walk,ap)
 assert abp
 path=root+'/BP_CaveTrollBoss'
 if E.does_asset_exist(path):bp=load(path)
 else:
  f=u.BlueprintFactory();f.set_editor_property('parent_class',u.UmbraTrollBoss)
  bp=T.create_asset('BP_CaveTrollBoss',root,u.Blueprint,f)
 c=u.get_default_object(bp.generated_class())
 c.mesh.set_skeletal_mesh_asset(load('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
 c.mesh.set_anim_instance_class(abp.generated_class())
 c.mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 c.mesh.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
 grip=json.loads((P/'Scripts/CaveTrollGrip.json').read_text(encoding='utf8'))
 club=c.get_editor_property('club');club.set_static_mesh(load('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR'))
 club.set_editor_properties(dict(relative_location=u.Vector(*grip['location']),relative_rotation=u.Rotator(**grip['rotation']),relative_scale3d=u.Vector(grip['scale'],grip['scale'],grip['scale'])))
 for prop,suffix in [('alert_animation','IdleRoar01'),('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd'),('standing_death','IdleDeath01'),('kneeling_death','CriticalHitKneelDeath01')]:c.set_editor_property(prop,clip(suffix))
 attacks=[]
 # Source seconds: authored windows remain independent of rate; per-strike cooldown begins after the clip.
 rows=[('Sweep','AttackSwingLow01',[(1.55,1.98)],1.15,600.,5.,.8,1.0,False),
       ('Smash','AttackSwingSmashDown01',[(1.75,2.12)],1.1,650.,7.,1.4,1.5,False),
       ('Stomp','AttackPowerStomp01',[(1.64,1.8)],1.1,400.,8.,1.1,1.15,True),
       ('DoubleSweep','AttackSwingDoubleLow01',[(1.55,1.92),(2.65,3.02)],1.1,650.,10.,1.2,.8,False),
       ('TurnSmash','AttackSwingTurnAroundSmash',[(1.7,2.1)],1.0,600.,9.,1.35,1.4,False),
       ('TripleCombo','Attack3SwingCombo',[(1.65,2.05),(3.05,3.4),(4.7,5.1)],1.1,700.,14.,1.6,.9,False)]
 for name,suffix,windows,rate,reach,cooldown,recovery,mult,stomp in rows:
  damage=u.UmbraPhysicalDamageConfig(typed=u.UmbraTypedDamageConfig(model=u.UmbraDamageModel.EXPLICIT_CHANNELS,channels=[u.UmbraAttackDamageChannel(type=u.UmbraWeaponDamageType.BLUNT,attack_power_coefficient=mult)],can_critical=False))
  a=u.UmbraTrollAttack(id=name,animation=clip(suffix),play_rate=rate,windows=[u.UmbraTrollHitWindow(start=x,end=y) for x,y in windows],damage=damage,maximum_range=reach,cooldown=cooldown,recovery=recovery,facing_lock_time=.65,stomp=stomp)
  # Python strips the b prefix from reflected bool properties.
  attacks.append(a)
 c.set_editor_property('attacks',attacks)
 c.set_editor_property('ai_behavior_enabled',True)
 c.set_editor_property('behavior_test_only',True)
 bar=c.get_component_by_class(u.UmbraEnemyHealthBarComponent)
 if bar:
  bar.set_editor_property('relative_location',u.Vector(0,0,380))
  bar.set_editor_property('widget_class',load('/Game/UI/Enemy/WBP_EnemyHealthBar').generated_class())
 c.set_editor_property('attack_highlight_material',load('/Game/Materials/MI_Highlight_Inst'))
 u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
 # Preserve the previous preview actor as an inactive reference.
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 assert level.load_level('/Game/Maps/L_Prototype')
 backup=out/'L_Prototype_before_boss.umap'
 if not backup.exists():shutil.copy2(P/'Content/Maps/L_Prototype.umap',backup)
 existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
 old=existing.get('Review_CaveTroll_Golem')
 boss=existing.get('Boss_CaveTroll')
 if not boss:boss=actors.spawn_actor_from_class(bp.generated_class(),u.Vector(0,750,300),u.Rotator(yaw=180))
 assert boss.get_class()==bp.generated_class()
 boss.set_actor_label('Boss_CaveTroll');boss.set_folder_path('Testing/CaveTrollBoss')
 boss.tags=['CaveTrollCombatBoss'];boss.set_editor_property('ai_behavior_enabled',True)
 boss.set_editor_property('behavior_test_only',True)
 if old:
  assert 'CaveTroll' in old.get_class().get_path_name()
  old.set_actor_hidden_in_game(True)
  for component in old.get_components_by_class(u.PrimitiveComponent):
   component.set_visibility(False,True)
 assert level.save_current_level()
 report['boss']={'path':boss.get_path_name(),'location':str(boss.get_actor_location()),'attacks':[str(a.id) for a in attacks]}
 report['result']='passed'
try:run()
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
