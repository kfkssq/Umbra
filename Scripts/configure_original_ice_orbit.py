"""Copy the standalone Overview ice sword and its original trail, preserving source art."""
import unreal as u,json,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitIceOriginal';out.mkdir(exist_ok=True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
mesh=next(a for a in actors if a.get_name()=='SkeletalMeshActor_14').get_component_by_class(u.SkeletalMeshComponent)
aura=next(a for a in actors if a.get_name()=='NiagaraActor_7').get_component_by_class(u.NiagaraComponent)
assert mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SK_Dual_Blade_Talon'
assert mesh.get_material(0).get_name()=='M_Weapon_Ice'
assert aura.get_asset().get_name()=='NS_Sword_Ice'
bp=u.UmbraSkillEditorLibrary.create_original_orbit_visual(mesh,aura,'/Game/Skills/Greystone/FX/BP_OrbitSword_OriginalIce')
assert bp and u.EditorAssetLibrary.save_loaded_asset(bp,False)
source='/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Ice'
destination='/Game/Skills/Greystone/FX/NS_OrbitSword_OriginalIceTrail'
trail=u.load_asset(destination) if u.EditorAssetLibrary.does_asset_exist(destination) else u.EditorAssetLibrary.duplicate_asset(source,destination)
assert trail
source_report=u.UmbraSkillEditorLibrary.filter_wave_emitters(u.load_asset(source),[])
copy_report=u.UmbraSkillEditorLibrary.filter_wave_emitters(trail,[])
(out/'source_trail.txt').write_text(source_report,encoding='utf8')
(out/'adapted_trail.txt').write_text(copy_report,encoding='utf8')
signature=lambda report:[line for line in report.splitlines() if line.startswith(('USER ','Emitter ','/Game/','Niagara')) and not line.startswith('USER User.Orbit')]
assert signature(source_report)==signature(copy_report),'source emitters, materials or user defaults changed'
assert u.UmbraSkillEditorLibrary.extend_original_orbit_trail(trail)
assert u.UmbraSkillEditorLibrary.bind_original_fire_trail(trail) # Same owner-centered tip sampling as fire.
assert u.EditorAssetLibrary.save_loaded_asset(trail,False)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
styles=dict(d.orbit_school_visuals);style=styles[u.UmbraWeaponDamageType.COLD]
style.set_editor_properties(dict(source_visual=bp.generated_class(),source_rotation=u.Rotator(pitch=-90,yaw=0,roll=0),trail=trail,source_trail_cleanup_delay=3.2))
styles[u.UmbraWeaponDamageType.COLD]=style;d.set_editor_property('orbit_school_visuals',styles)
saved=u.EditorAssetLibrary.save_loaded_asset(d,False)
if not saved:
    time.sleep(10);saved=u.EditorAssetLibrary.save_loaded_asset(d,False)
assert saved
(out/'source.json').write_text(json.dumps(dict(mesh_actor=mesh.get_owner().get_name(),aura_actor=aura.get_owner().get_name(),mesh=mesh.get_editor_property('skeletal_mesh_asset').get_path_name(),material=mesh.get_material(0).get_path_name(),mesh_transform=str(mesh.get_world_transform()),aura_transform=str(aura.get_world_transform()),prefab=bp.get_path_name(),trail=trail.get_path_name()),indent=2),encoding='utf8')
for asset,name in [(u.load_asset(source),'source_trail'),(trail,'adapted_trail')]:
    if not asset:continue
    task=u.AssetExportTask();task.set_editor_properties(dict(object=asset,filename=str(out/(name+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()))
    assert u.Exporter.run_asset_export_task(task)
    if isinstance(asset,u.NiagaraSystem):(out/(name+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(asset,[]),encoding='utf8')
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/L_Prototype')
exec(compile((Path(u.Paths.project_dir())/'Scripts/smoke_original_ice_orbit.py').read_text(encoding='utf8'),'smoke_original_ice_orbit.py','exec'))
