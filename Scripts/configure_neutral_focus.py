"""Explicit neutral-focus VFX authoring; preserves fire assets and all combat values."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'NeutralFocus';out.mkdir(exist_ok=True)
root='/Game/Skills/Greystone/FX/';report={}
for suffix,source in [('Start',root+'NS_BattleFocus_Start')]:
 path=root+'NS_BattleFocus_Neutral'+suffix
 if u.EditorAssetLibrary.does_asset_exist(path):continue
 obj=u.EditorAssetLibrary.duplicate_asset(source,path)
 assert obj,path
 report[suffix]={'before':u.UmbraSkillEditorLibrary.audit_niagara_colors(obj),'changed':u.UmbraSkillEditorLibrary.whiten_neutral_focus(obj)}
 assert report[suffix]['changed']>0,report[suffix]
 assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
d.set_editor_properties(dict(focus_neutral_start_niagara=u.load_asset(root+'NS_BattleFocus_NeutralStart'),focus_neutral_loop_niagara=u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_BraveryRing'),focus_neutral_loop_offset=u.Vector(0,0,0),focus_neutral_loop_scale=u.Vector(1,1,1)))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
