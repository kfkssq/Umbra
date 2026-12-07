"""Read current hero graphs and CDOs without saving assets."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueParityRepair'
out.mkdir(exist_ok=True)
r={}
paths=['/Game/Blueprints/Player/Greystone_AnimBlueprint','/Game/Characters/Rogue/ABP_Sparrow','/Game/UI/HeroPortrait/WBP_HeroPortrait','/Game/Blueprints/Player/BP_UmbraPlayerController']
paths += [p for p in u.EditorAssetLibrary.list_assets('/Game/ParagonSparrow',True,False) if 'AnimBlueprint' in p or p.endswith('Sparrow_AnimBP')]
for p in paths:
 a=u.load_asset(p)
 if a:
  try:r[p]=u.UmbraSkillEditorLibrary.describe_template_behavior(a)
  except Exception as e:r[p]=str(e)
for hero,p in [('Greystone','/Game/Blueprints/Player/BP_UmbraPlayerCharacter'),('Sparrow','/Game/Characters/Rogue/BP_Sparrow')]:
 c=u.get_default_object(u.load_asset(p).generated_class())
 r[hero]={'mesh':str(c.mesh.get_skeletal_mesh_asset()),'anim':str(c.mesh.get_editor_property('anim_class'))}
for p in u.EditorAssetLibrary.list_assets('/Game/ParagonSparrow',True,False):
 if any(s in p.lower() for s in ['idle','frontend','locomotion_bs']):
  a=u.load_asset(p)
  r[p]={'class':a.get_class().get_name()}
  for prop in ['additive_anim_type','ref_pose_seq','sequence_length','sample_data','blend_parameters']:
   try:r[p][prop]=str(a.get_editor_property(prop))
   except Exception:pass
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.log('ROGUE_PARITY_AUDIT_COMPLETE')
