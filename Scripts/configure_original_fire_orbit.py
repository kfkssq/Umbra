"""Copy the actual Overview fire sword components; save only a new project prefab and its skill reference."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitFireOriginal';out.mkdir(exist_ok=True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
mesh_actor=next(a for a in actors if a.get_name()=='SkeletalMeshActor_11')
aura_actor=next(a for a in actors if a.get_name()=='NiagaraActor_1')
mesh=mesh_actor.get_component_by_class(u.SkeletalMeshComponent);aura=aura_actor.get_component_by_class(u.NiagaraComponent)
assert mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SK_Dual_Blade_Talon'
assert aura.get_asset().get_name()=='NS_Sword_Fire'
bp=u.UmbraSkillEditorLibrary.create_original_fire_visual(mesh,aura,'/Game/Skills/Greystone/FX/BP_OrbitSword_OriginalFire')
assert bp and bp.generated_class()
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_fire_visual',bp.generated_class())
d.set_editor_property('orbit_fire_rotation',u.Rotator(pitch=-90,yaw=0,roll=0))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(mesh=mesh.get_editor_property('skeletal_mesh_asset').get_path_name(),material=mesh.get_material(0).get_path_name(),aura=aura.get_asset().get_path_name(),prefab=bp.get_path_name(),mesh_transform=str(mesh.get_world_transform()),aura_transform=str(aura.get_world_transform()),damage_unchanged=True),indent=2),encoding='utf8')
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/L_Prototype')
exec(compile((Path(u.Paths.project_dir())/'Scripts/smoke_original_fire_orbit.py').read_text(encoding='utf8'),'smoke_original_fire_orbit.py','exec'))
