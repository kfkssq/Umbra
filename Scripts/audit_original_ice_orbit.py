"""Read the Overview ice composition and original Niagara graphs without saving source assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitIceOriginal';out.mkdir(exist_ok=True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
aura=next(c for a in actors if a.get_class().get_name()=='NiagaraActor' for c in a.get_components_by_class(u.NiagaraComponent) if c.get_asset() and c.get_asset().get_name()=='NS_Sword_Ice')
meshes=[c for a in actors for c in a.get_components_by_class(u.SkeletalMeshComponent) if c.get_editor_property('skeletal_mesh_asset') and c.get_editor_property('skeletal_mesh_asset').get_name()=='SK_Dual_Blade_Talon']
mesh=min(meshes,key=lambda c:(c.get_world_location()-aura.get_world_location()).length())
row=dict(mesh_actor=mesh.get_owner().get_name(),aura_actor=aura.get_owner().get_name(),mesh=mesh.get_editor_property('skeletal_mesh_asset').get_path_name(),materials=[mesh.get_material(i).get_path_name() for i in range(mesh.get_num_materials())],mesh_transform=str(mesh.get_world_transform()),aura_transform=str(aura.get_world_transform()))
(out/'source.json').write_text(json.dumps(row,indent=2),encoding='utf8')
for path in ['/Game/Asset/SlashTrailElemental/Niagara/Sword/NS_Sword_Ice','/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Ice']:
    system=u.load_asset(path);assert system
    (out/(system.get_name()+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(system,[]),encoding='utf8')
    task=u.AssetExportTask();task.set_editor_properties(dict(object=system,filename=str(out/(system.get_name()+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()))
    assert u.Exporter.run_asset_export_task(task)
u.SystemLibrary.quit_editor()
