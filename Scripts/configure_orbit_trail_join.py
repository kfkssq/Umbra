import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitTrailJoin';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
for name,system in [('fire',d.orbit_fire_trail),('ice',d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].trail),('poison',d.orbit_school_visuals[u.UmbraWeaponDamageType.POISON].trail)]:
 assert u.UmbraSkillEditorLibrary.bind_original_fire_trail(system)
 assert u.EditorAssetLibrary.save_loaded_asset(system,False)
 t=u.AssetExportTask();t.set_editor_properties(dict(object=system,filename=str(out/(name+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));assert u.Exporter.run_asset_export_task(t)
u.SystemLibrary.quit_editor()
