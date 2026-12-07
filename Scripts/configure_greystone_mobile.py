"""Narrow UE-only authoring. Preserve DA, movement tuning, official EventGraph and non-wave routes."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir());out=root/'Saved/GreystoneMobileCombat';E=u.EditorAssetLibrary
bp=u.load_asset('/Game/Blueprints/Player/Greystone_AnimBlueprint');m=u.load_asset('/Game/Skills/Greystone/AM_SlashWave')
for obj in [bp,m]:
 dest='/Game/Skills/Greystone/RollbackMobile20261207/'+obj.get_name()
 if not E.does_asset_exist(dest):assert E.duplicate_asset(obj.get_path_name().split('.')[0],dest);assert E.save_asset(dest,False)
def export(name):
 t=u.AssetExportTask();t.object=bp;t.filename=str(out/name);t.automated=True;t.prompt=False;assert u.Exporter.run_asset_export_task(t)
export('graph-pre-author.copy')
movement=u.load_asset('/Game/Skills/Greystone/BS_Greystone_CastMovement');assert movement
report={'preserved_attack_movement':movement.get_path_name()}
assert u.UmbraSkillEditorLibrary.configure_greystone_mobile_graph(bp,movement)
export('graph-after.copy');assert E.save_loaded_asset(bp,False)
report['blend_before']={n:m.get_editor_property(n).get_editor_property('blend_time') for n in ['blend_in','blend_out']}
for name in ['blend_in','blend_out']:
 b=m.get_editor_property(name);b.set_editor_property('blend_time',.025);m.set_editor_property(name,b)
assert E.save_loaded_asset(m,False)
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
