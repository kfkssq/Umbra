"""Explicit low-bow basic attack authoring. Never edits vendor, skills 1-3 or presentation studios."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueBowDown';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
report={'status':'started','changes':[]}
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 assert a.get_path_name().startswith(('/Game/Skills/Rogue/','/Game/Characters/Rogue/'))
 if isinstance(a,u.Blueprint):u.BlueprintEditorLibrary.compile_blueprint(a)
 assert E.save_loaded_asset(a,False)
try:
 base='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
 idle=load(base+'Travel_Mode_Idle_BowDown');run=load(base+'Sprint_Fwd');draw=load(base+'RMB_Drawback');fire=load(base+'Primary_Fire_Med')
 path='/Game/Skills/Rogue/A_BasicBowDown60'
 if E.does_asset_exist(path):clip=u.load_asset(path)
 else:
  factory=u.AnimSequenceFactory();factory.set_editor_property('target_skeleton',idle.get_editor_property('skeleton'))
  clip=u.AssetToolsHelpers.get_asset_tools().create_asset('A_BasicBowDown60','/Game/Skills/Rogue',u.AnimSequence,factory)
 assert clip
 assert u.UmbraSkillEditorLibrary.author_rogue_bow_down(idle,run,draw,fire,clip)
 save(clip)
 path='/Game/Skills/Rogue/AM_BasicBowDown'
 montage=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/Rogue/AM_Primary',path)
 assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,clip,1)
 for name,value in [('blend_in',.12),('blend_out',.16)]:
  blend=montage.get_editor_property(name);blend.set_editor_property('blend_time',value);montage.set_editor_property(name,blend)
 save(montage)
 abp=load('/Game/Characters/Rogue/ABP_RogueBowDown');ad=u.get_default_object(abp.generated_class())
 assert u.UmbraRogueLocomotionLibrary.configure_speed_blend(abp)
 ad=u.get_default_object(abp.generated_class())
 ad.set_editor_properties(dict(basic_bow_montage=montage,release_pose_time=28/60,lower_pose_time=46/60,source_run_speed=775.,full_stride_speed=180.))
 save(abp)
 ga=load('/Game/Skills/Rogue/GA_SparrowBasicAttack');g=u.get_default_object(ga.generated_class())
 report['attack_before']={n:str(g.get_editor_property(n)) for n in ['attack_montages','base_attack_interval','attack_windup_ratio','movement_cancel_blend_out_time']}
 g.set_editor_properties(dict(attack_montages=[montage],high_speed_attack_montages=[montage],enable_high_speed_attack_mode=False,
  base_attack_interval=1.1,attack_windup_ratio=(28/60)/1.1,visual_strike_time_overrides={montage:28/60},movement_cancel_blend_out_time=.22))
 save(ga)
 bp=load('/Game/Characters/Rogue/BP_Sparrow');cdo=u.get_default_object(bp.generated_class())
 report['anim_class_before']=str(cdo.mesh.anim_class)
 cdo.mesh.set_anim_instance_class(abp.generated_class());save(bp)
 report.update(status='configured_pending_PIE',release=28/60,lower=46/60,period=1.1,graph=u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(abp,montage))
except Exception:
 report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
finally:
 (out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 u.SystemLibrary.quit_editor()
