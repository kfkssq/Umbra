import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
mat=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Wall_Crypt_Var_01').get_material(0)
cube=u.load_asset('/Engine/BasicShapes/Cube')
report={}
for map_path in ['/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo','/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue']:
    assert level.load_level(map_path)
    all_actors=list(actors.get_all_level_actors());demo=next(a for a in all_actors if isinstance(a,u.UmbraDungeonDemo));props=list(demo.interactions)
    for i in [2,4]:
        pos=props[i].location
        base=next(a for a in all_actors if a.get_actor_label()=='Interact_'+str(i))
        base.static_mesh_component.set_static_mesh(cube);base.static_mesh_component.set_material(0,mat)
        base.set_actor_scale3d(u.Vector(1.25,.85,.10));base.set_actor_location(u.Vector(pos.x,pos.y,5),False,False)
        # A hollow stone coffer, assembled from project primitives using the existing stone material.
        for side,dx,dy,sx,sy in [('L',-57.5,0,.10,.85),('R',57.5,0,.10,.85),('Back',0,-37.5,1.05,.10),('Front',0,37.5,1.05,.10)]:
            label='CacheWall_'+str(i)+'_'+side
            wall=next((a for a in all_actors if a.get_actor_label()==label),None)
            if not wall:wall=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(pos.x+dx,pos.y+dy,35));wall.set_actor_label(label)
            wall.static_mesh_component.set_static_mesh(cube);wall.static_mesh_component.set_material(0,mat)
            wall.static_mesh_component.set_collision_profile_name('NoCollision')
            wall.set_actor_scale3d(u.Vector(sx,sy,.60));wall.set_actor_location(u.Vector(pos.x+dx,pos.y+dy,35),False,False)
        candle=next(a for a in all_actors if a.get_actor_label()=='Candle_'+str(i));candle.set_actor_hidden_in_game(True)
        lid=next((a for a in all_actors if a.get_actor_label()=='RewardLid_'+str(i)),None)
        if not lid:lid=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(pos.x,pos.y,67));lid.set_actor_label('RewardLid_'+str(i))
        lid.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE);lid.static_mesh_component.set_static_mesh(cube);lid.static_mesh_component.set_material(0,mat);lid.static_mesh_component.set_collision_profile_name('NoCollision')
        lid.set_actor_scale3d(u.Vector(1.35,.95,.14));lid.set_actor_location(u.Vector(pos.x,pos.y,67),False,False);lid.set_actor_rotation(u.Rotator(),False)
        props[i].set_editor_property('reward_lid',lid)
        props[i].set_editor_property('opened_lid_transform',u.Transform(location=u.Vector(pos.x,pos.y-45,105),rotation=u.Rotator(roll=65),scale=u.Vector(1.35,.95,.14)))
    demo.set_editor_property('interactions',props)
    assert level.save_current_level();report[map_path]='two one-use cache lids configured'
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
(out/'chests.json').write_text(json.dumps(report,indent=2),encoding='utf8')



