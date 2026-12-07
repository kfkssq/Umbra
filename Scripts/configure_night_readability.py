"""UE-only finishing pass on the two independent demo maps; no studio or vendor edits."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
material=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Wall_Crypt_Var_01').get_material(0)
report={}
for path in ['/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo','/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue']:
    assert level.load_level(path)
    current=list(actors.get_all_level_actors())
    for a in current:
        if isinstance(a,u.TextRenderActor):a.set_actor_rotation(u.Rotator(pitch=90,yaw=180),False)
        if isinstance(a,u.StaticMeshActor) and a.get_actor_label().startswith('Wall_'):
            a.set_actor_hidden_in_game(False);a.static_mesh_component.set_material(0,material)
    fill=next((a for a in current if a.get_actor_label()=='AshenVigil_CoolFill'),None)
    if not fill:
        fill=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(8000,0,1600),u.Rotator(pitch=-55,yaw=145))
        fill.set_actor_label('AshenVigil_CoolFill')
    fill.light_component.set_editor_property('intensity',1.5)
    fill.light_component.set_editor_property('cast_shadows',False)
    fill.light_component.set_editor_property('forward_shading_priority',0)
    for a in current:
        if isinstance(a,u.DirectionalLight) and a!=fill:a.light_component.set_editor_property('forward_shading_priority',1)
    fill.light_component.set_light_color(u.LinearColor(.5,.65,1.,1.))
    assert level.save_current_level()
    report[path]={'fill_intensity':1.5,'fill_shadows':False,'text_facing':'pitch90 yaw180','wall_plinth':'existing collision proxy visible with stone'}
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
(out/'readability.json').write_text(json.dumps(report,indent=2),encoding='utf8')
