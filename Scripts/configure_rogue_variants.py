"""Opt in approved Rogue mutations. Existing WBP appearance is untouched."""
import unreal as u,json,hashlib,os
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir())/'RogueVariants';out.mkdir(exist_ok=True)
report={}
for name in ['RapidFire','PenetratingShot']:
 d=u.load_asset('/Game/Skills/Rogue/DA_'+name);assert d.use_level_damage
 backup='/Game/Skills/Rogue/ArrowComparison/Rollback/DA_'+name+'_BeforeVariants'
 if not E.does_asset_exist(backup):
  assert E.duplicate_asset(d.get_path_name().split('.')[0],backup);assert E.save_asset(backup,False)
 d.set_editor_property('enable_branches',True)
 assert E.save_loaded_asset(d,False)
 report[name]={'enabled':d.enable_branches,'tuning':str(d.branch_tuning),'backup':backup}
report['skill_tree_asset_sha256']=hashlib.sha256((Path(u.Paths.project_dir())/'Content/UI/Skills/WBP_SkillTree.uasset').read_bytes()).hexdigest()
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if os.environ.get('UMBRA_VARIANT_SMOKE')=='1':
 p=Path(u.Paths.project_dir())/'Scripts/smoke_rogue_variants.py'
 exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{})
else:u.SystemLibrary.quit_editor()
