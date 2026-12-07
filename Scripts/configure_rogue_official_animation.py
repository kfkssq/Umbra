"""Historical rejected V2 authoring. Current workflow: configure_rogue_official_baseline.py and its staged variants.
Do not rerun this script to configure the current accepted workflow; it restores the rejected timings.
"""
import unreal as u,json,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueOfficialV2';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;r={'status':'started'}
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):assert E.save_loaded_asset(a,False),a.get_path_name()
try:
 base='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
 idle=load(base+'Travel_Mode_Idle_BowDown')
 clips=[]
 for name,src,a,b,d in [('A_BowMoveStart','Sprint_Fwd_Start',0.,.45,.30),('A_BowMoveStop','Sprint_Fwd_Stop',.35,1.10,.45)]:
  path='/Game/Characters/Rogue/Animation/'+name
  if E.does_asset_exist(path):clip=load(path)
  else:
   factory=u.AnimSequenceFactory();factory.set_editor_property('target_skeleton',idle.get_editor_property('skeleton'))
   clip=u.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Characters/Rogue/Animation',u.AnimSequence,factory)
  assert u.UmbraRogueLocomotionLibrary.bake_locomotion_range(load(base+src),clip,a,b,d)
  save(clip);clips.append(clip)
 path='/Game/Characters/Rogue/Animation/BS_BowDownLean'
 bs=load(path) if E.does_asset_exist(path) else E.duplicate_asset(base+'Blendspaces/JogFwdSlopeLean',path)
 samples=list(bs.get_editor_property('sample_data'));mapping=[]
 for s in samples:
  old=s.get_editor_property('animation');new=load(base+old.get_name().replace('Jog_','Sprint_'))
  s.set_editor_property('animation',new);mapping.append([old.get_path_name(),new.get_path_name()])
 bs.set_editor_property('sample_data',samples);save(bs)
 path='/Game/Characters/Rogue/ABP_SparrowOfficial'
 bp=load(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Sparrow_AnimBlueprint',path)
 u.BlueprintEditorLibrary.reparent_blueprint(bp,u.UmbraOfficialBowAnimInstance)
 assert u.UmbraRogueLocomotionLibrary.configure_official_graph(bp,idle,clips[0],clips[1],bs)
 path='/Game/Skills/Rogue/A_BasicBowOfficial'
 if E.does_asset_exist(path):attack=load(path)
 else:
  factory=u.AnimSequenceFactory();factory.set_editor_property('target_skeleton',idle.get_editor_property('skeleton'))
  attack=u.AssetToolsHelpers.get_asset_tools().create_asset('A_BasicBowOfficial','/Game/Skills/Rogue',u.AnimSequence,factory)
 assert u.UmbraSkillEditorLibrary.author_rogue_bow_down(idle,load(base+'Sprint_Fwd'),load(base+'RMB_Drawback'),load(base+'Primary_Fire_Med'),attack)
 save(attack)
 path='/Game/Skills/Rogue/AM_BasicBowOfficial'
 montage=load(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Skills/Rogue/AM_BasicBowDown',path)
 assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,attack,1)
 save(montage)
 ga=load('/Game/Skills/Rogue/GA_SparrowBasicAttack');gad=u.get_default_object(ga.generated_class())
 gad.set_editor_properties(dict(attack_montages=[montage],high_speed_attack_montages=[montage],visual_strike_time_overrides={montage:28/60}))
 u.BlueprintEditorLibrary.compile_blueprint(ga);save(ga)
 d=u.get_default_object(bp.generated_class());d.set_editor_properties(dict(basic_bow_montage=montage,source_run_speed=775.,full_stride_speed=180.,release_pose_time=28/60,lower_pose_time=46/60,transition_reference_speed=500.))
 save(bp)
 desc=u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(bp,None)
 assert 'LayeredBoneBlendCount=1' in desc and 'AnimGraphNode_LegIK' in desc and 'Node JogStop' in desc
 (out/'OfficialAdapted.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 player=load('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(player.generated_class())
 old=out/'configuration.json'
 r['before']=json.loads(old.read_text(encoding='utf8')).get('before',{}) if old.exists() else {}
 if not r['before']:r['before']={'anim_class':str(c.mesh.anim_class),'primary_attack_turn_duration':c.primary_attack_turn_duration}
 c.mesh.set_anim_instance_class(bp.generated_class());c.set_editor_property('primary_attack_turn_duration',.14)
 u.BlueprintEditorLibrary.compile_blueprint(player);save(player)
 r.update(status='configured_pending_PIE',graph=desc,run_samples=mapping)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.SystemLibrary.quit_editor()
