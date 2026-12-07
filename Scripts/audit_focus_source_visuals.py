"""Read-only editor audit of held blade, source prefabs and existing audio configuration."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'FocusOriginal';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
report={'focus':{str(n):str(d.get_editor_property(n)) for n in ['focus_sword_bone','focus_trail_root','focus_trail_tip','focus_sword_mesh','focus_trail_niagara','focus_loop_niagara','focus_loop_sound','enchantment_audio','school_gated_fire']},'prefabs':{},'resources':[]}
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for name in ['OriginalFire','OriginalIce','PoisonWater']:
    bp=u.load_asset('/Game/Skills/Greystone/FX/BP_OrbitSword_'+name)
    a=actors.spawn_actor_from_class(bp.generated_class(),u.Vector())
    report['prefabs'][name]=[]
    for c in a.get_components_by_class(u.SceneComponent):
        row={'name':c.get_name(),'transform':str(c.get_world_transform())}
        if isinstance(c,u.SkeletalMeshComponent):
            row.update(mesh=str(c.skeletal_mesh_asset),bounds=str(u.SystemLibrary.get_component_bounds(c)),materials=[str(x) for x in c.get_materials()])
        if isinstance(c,u.NiagaraComponent):row.update(system=str(c.get_asset()))
        report['prefabs'][name].append(row)
    actors.destroy_actor(a)
for path in ['/Game/Asset/SlashTrailElemental','/Game/Asset/Audio/Libraries','/Game/Skills/Greystone/Audio']:
    report['resources']+=list(u.EditorAssetLibrary.list_assets(path,True,False))
audio=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
task=u.AssetExportTask();task.set_editor_properties(dict(object=audio,filename=str(out/'audio_library.t3d'),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));u.Exporter.run_asset_export_task(task)
(out/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()


