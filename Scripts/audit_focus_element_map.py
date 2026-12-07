"""Inspect the actual source-map combinations before assigning remaining schools. Never save map."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'FocusOriginal';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Asset/SlashTrailElemental/Map/Overview')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors();meshes=[];effects=[]
for actor in actors:
    mesh=actor.get_component_by_class(u.SkeletalMeshComponent)
    if mesh and mesh.skeletal_mesh_asset:
        meshes.append((actor,mesh))
    fx=actor.get_component_by_class(u.NiagaraComponent)
    if fx and fx.get_asset():effects.append((actor,fx))
report=[]
for actor,mesh in meshes:
    if mesh.skeletal_mesh_asset.get_name()!='SK_Dual_Blade_Talon':continue
    center,extent,radius=u.SystemLibrary.get_component_bounds(mesh)
    nearest=sorted(effects,key=lambda pair:(pair[1].get_world_location()-center).length())[:3]
    report.append(dict(actor=actor.get_name(),label=actor.get_actor_label(),transform=str(mesh.get_world_transform()),material=[x.get_path_name() for x in mesh.get_materials()],nearby=[dict(actor=a.get_name(),system=fx.get_asset().get_path_name(),distance=(fx.get_world_location()-center).length(),transform=str(fx.get_world_transform())) for a,fx in nearest]))
(out/'element_map.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
for name in ['Electric','Mystic','Dark']:
    for category,prefix in [('Sword','NS_Sword_'),('SlashTrail','NS_SlashTrail_')]:
        asset=u.load_asset('/Game/Asset/SlashTrailElemental/Niagara/'+category+'/'+prefix+name)
        (out/(prefix+name+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(asset,[]),encoding='utf8')
u.SystemLibrary.quit_editor()
