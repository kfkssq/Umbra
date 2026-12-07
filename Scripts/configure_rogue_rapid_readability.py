"""Stage 1: only the unenchanted Rapid Fire presentation; no combat tuning."""
import unreal as u, json, os
from pathlib import Path
E=u.EditorAssetLibrary
d=u.load_asset('/Game/Skills/Rogue/DA_RapidFire')
backup='/Game/Skills/Rogue/ArrowComparison/Rollback/DA_RapidFire_BeforeReadability'
if not E.does_asset_exist(backup):
 assert E.duplicate_asset(d.get_path_name().split('.')[0],backup)
 assert E.save_asset(backup,False)
v=d.arrow_base_visual
before=str(v)
v.set_editor_properties(dict(
 flight=u.load_asset('/Game/Skills/Rogue/ArrowComparison/Neutral/NS_Arrow_Neutral'),
 scale=u.Vector(.45,.45,.45), replace_arrow_mesh=False,
 trail_color=u.LinearColor(.9,.73,.44,1), trail_length=300.,trail_seconds=.16,trail_width=11.,
 impact_scale=u.Vector(.4,.4,.4)))
d.set_editor_property('arrow_base_visual',v)
assert E.save_loaded_asset(d,False)
out=Path(u.Paths.project_saved_dir())/'RogueRapidReadability';out.mkdir(exist_ok=True)
(out/'configuration.json').write_text(json.dumps(dict(before=before,after=str(v),backup=backup),indent=2),encoding='utf8')
if os.environ.get('UMBRA_RECORD_READABILITY')=='1':
 script=Path(u.Paths.project_dir())/'Scripts/record_rogue_arrow_comparison.py'
 exec(compile(script.read_text(encoding='utf8'),str(script),'exec'),{})
else:u.SystemLibrary.quit_editor()
