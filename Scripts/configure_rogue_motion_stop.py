import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;out=Path(u.Paths.project_saved_dir())/'RogueMobile/MotionRepair'
bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');abp=u.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowMobileCore')
def export(a,name):
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/name),automated=True,prompt=False));assert u.Exporter.run_asset_export_task(t)
for a in [bp,abp]:
 path='/Game/Characters/Rogue/Review/RollbackMotionStop20261207/'+a.get_name()
 assert not E.does_asset_exist(path),'Do not overwrite rollback'
 assert E.duplicate_asset(a.get_path_name().split('.')[0],path);assert E.save_asset(path,False)
export(abp,'before.copy')
c=u.get_default_object(bp.generated_class());keys=['ground_friction','max_acceleration','braking_deceleration_walking','use_separate_braking_friction','braking_friction','max_walk_speed']
before={k:str(c.character_movement.get_editor_property(k)) for k in keys}
c.set_editor_property('bow_locomotion_reference_speeds',u.Vector(380,260,270));assert E.save_loaded_asset(bp,False)
assert u.UmbraSparrowBaselineLibrary.configure_mobile_stop_exit(abp);export(abp,'after.copy');assert E.save_loaded_asset(abp,False)
after={k:str(c.character_movement.get_editor_property(k)) for k in keys};assert before==after
(out/'application.json').write_text(json.dumps({'movement_preserved':after,'bow_reference_cm_s':[380,260,270],'resource_costs':{n:u.load_asset('/Game/Skills/Rogue/DA_'+n).resource_cost for n in ['RapidFire','PenetratingShot']}},indent=2))
u.SystemLibrary.quit_editor()
