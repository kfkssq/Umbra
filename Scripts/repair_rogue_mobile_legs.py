"""Narrow repair of the inspected final pose selector; no montage, BP defaults or skill DA writes."""
import unreal as u
import json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueMobile'/'LegRepair'
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
abp=u.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowMobileCore')
assert abp

def export(name):
    task=u.AssetExportTask();task.object=abp;task.filename=str(out/name);task.automated=True;task.prompt=False
    assert u.Exporter.run_asset_export_task(task)
export('before.copy')
rollback='/Game/Characters/Rogue/Review/RollbackMobileLegs/ABP_SparrowMobileCore'
if not E.does_asset_exist(rollback):
    assert E.duplicate_asset(abp.get_path_name().split('.')[0],rollback)
    assert E.save_asset(rollback,False)
spaces=[u.load_asset('/Game/Characters/Rogue/Review/BS_MobileBow'+s) for s in ['Start','Run','Stop']]
assert all(spaces)
assert u.UmbraSkillEditorLibrary.configure_bow_mobile_graph(abp,*spaces),'Selector differs from expected graph; no save'
export('after.copy')
assert E.save_loaded_asset(abp,False)
assert u.UmbraSkillEditorLibrary.configure_bow_mobile_graph(abp,*spaces),'Idempotence check'
report={'rollback':rollback,'saved_only':abp.get_path_name(),'costs':{s:u.load_asset('/Game/Skills/Rogue/DA_'+s).resource_cost for s in ['RapidFire','PenetratingShot']}}
(out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
