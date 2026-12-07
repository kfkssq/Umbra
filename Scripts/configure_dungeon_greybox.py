"""Create a NEW map through UE only. Refuses to overwrite an authored map."""
import unreal as u
import json, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from dungeon_greybox_layout import *

out = Path(u.Paths.project_saved_dir()).resolve()/'DungeonGreybox'
out.mkdir(exist_ok=True)
report = {'map': MAP, 'result': 'running'}
E = u.EditorAssetLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)

def material(name, color):
    path = ROOT+'/Materials/'+name
    assert not E.does_asset_exist(path), 'Existing asset: '+path
    m = u.AssetToolsHelpers.get_asset_tools().create_asset(name, ROOT+'/Materials', u.Material, u.MaterialFactoryNew())
    node = u.MaterialEditingLibrary.create_material_expression(m, u.MaterialExpressionConstant3Vector)
    node.set_editor_property('constant', u.LinearColor(*color, 1))
    u.MaterialEditingLibrary.connect_material_property(node, '', u.MaterialProperty.MP_BASE_COLOR)
    rough = u.MaterialEditingLibrary.create_material_expression(m, u.MaterialExpressionConstant)
    rough.set_editor_property('r', .9)
    u.MaterialEditingLibrary.connect_material_property(rough, '', u.MaterialProperty.MP_ROUGHNESS)
    u.MaterialEditingLibrary.recompile_material(m)
    assert E.save_loaded_asset(m, False)
    return m

def block(label, pos, size, mat, collision=True):
    a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(*pos))
    a.set_actor_label(label)
    a.set_folder_path('Greybox/'+label.split('_')[0])
    c = a.static_mesh_component
    c.set_static_mesh(cube)
    c.set_material(0, mat)
    c.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
    a.set_actor_scale3d(u.Vector(*(v/100 for v in size)))
    return a

try:
    assert not E.does_asset_exist(MAP), 'Refusing to overwrite existing map'
    assert level.new_level_from_template(MAP, TEMPLATE)
    # Only destroy actors in the new copy; retain the template's real brush/nav configuration.
    for a in actors.get_all_level_actors():
        if isinstance(a, (u.StaticMeshActor, u.UmbraARPGEnemyCharacter, u.UmbraEnemySpawner, u.PlayerStart, u.DirectionalLight, u.SkyLight)):
            actors.destroy_actor(a)
    cube = u.load_asset('/Engine/BasicShapes/Cube')
    floor = material('M_Greybox_Floor', (.20,.225,.24))
    wall = material('M_Greybox_Wall', (.36,.38,.39))
    trim = material('M_Greybox_Path', (.48,.32,.12))
    side = material('M_Greybox_Side', (.12,.32,.36))
    boss = material('M_Greybox_Boss', (.35,.12,.10))
    cells = floor_cells()
    # Merge equal row runs vertically: seamless floor union, no overlapping coplanar tiles.
    rectangles = {}
    for iy in sorted({y for _,y in cells}):
        for x0,x1 in runs(x for x,y in cells if y==iy):
            rectangles.setdefault((x0,x1), []).append(iy)
    floor_count = 0
    for (x0,x1),ys in rectangles.items():
        for y0,y1 in runs(ys):
            block('Floor_%03d'%floor_count, ((x0+x1)*50,(y0+y1)*50,-30), ((x1-x0)*100,(y1-y0)*100,60), floor)
            floor_count += 1
    edges = {}
    for x,y in cells:
        for dx,dy,axis,line,value in [(1,0,'X',x+1,y),(-1,0,'X',x,y),(0,1,'Y',y+1,x),(0,-1,'Y',y,x)]:
            if (x+dx,y+dy) not in cells:
                edges.setdefault((axis,line),set()).add(value)
    count = 0
    for (axis,line),values in edges.items():
        for start,end in runs(values):
            pos = (line*100,(start+end)*50,55) if axis=='X' else ((start+end)*50,line*100,55)
            size = (40,(end-start)*100+40,110) if axis=='X' else ((end-start)*100+40,40,110)
            block('Wall_%03d'%count,pos,size,wall)
            count += 1
    for i,(x,y) in enumerate(PILLARS):
        block('Pillar_%02d'%i,(x,y,140),(160,160,280),wall)
    for name,x,y,sx,sy in ROOMS:
        marker = actors.spawn_actor_from_class(u.TargetPoint,u.Vector(x,y,100))
        marker.set_actor_label('Room_'+name)
        marker.set_folder_path('Greybox/RoomMarkers')
        marker.set_editor_property('tags',['DungeonRoom',name])
        # Small nonblocking inlays communicate function without hiding skill telegraphs.
        mat = side if 'Side' in name else boss if 'Boss' in name else trim
        for offset in [-160,160]:
            block('Inlay_'+name+str(offset),(x-350,y+offset,1),(120,25,2),mat,False)
    # Door thresholds: no overhead lintels or functional locks in stage one.
    for name,x,y,sx,sy in CORRIDORS:
        if sy>sx:
            block('Threshold_'+name,(x,y,1),(sx-100,30,2),side,False)
        else:
            block('Threshold_'+name,(x,y,1),(30,sy-100,2),trim,False)
    actors.spawn_actor_from_class(u.PlayerStart,u.Vector(0,0,100)).set_actor_label('PlayerStart_Entrance')
    nav = [a for a in actors.get_all_level_actors() if isinstance(a,u.NavMeshBoundsVolume)]
    assert len(nav)==1
    nav[0].set_actor_location(u.Vector(9300,2000,0),False,False)
    # Original brush is 3800 x 3800 x 600; explicit scaling covers the entire floor union.
    nav[0].set_actor_scale3d(u.Vector(22400/3800,8400/3800,2))
    nav[0].set_actor_label('DungeonNavigationBounds')
    for a in actors.get_all_level_actors():
        if isinstance(a,u.RecastNavMesh):
            a.set_editor_property('runtime_generation',u.RuntimeGenerationType.DYNAMIC)
            a.set_editor_property('force_rebuild_on_load',True)
    sun=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(8000,0,1600),u.Rotator(pitch=-60,yaw=-35,roll=0))
    sun.light_component.set_editor_property('intensity',3.0)
    sky=actors.spawn_actor_from_class(u.SkyLight,u.Vector(8000,0,1600))
    sky.light_component.set_editor_property('intensity',1.0)
    # Keep exposure predictable; lighting is neutral for collision/readability review.
    pp=actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector())
    pp.set_editor_property('unbound',True)
    settings=pp.get_editor_property('settings')
    settings.set_editor_property('override_auto_exposure_method',True)
    settings.set_editor_property('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
    settings.set_editor_property('override_auto_exposure_bias',True)
    settings.set_editor_property('auto_exposure_bias',8.0)
    pp.set_editor_property('settings',settings)
    editor.get_editor_world().get_world_settings().set_editor_property('default_game_mode',u.load_class(None,'/Game/Blueprints/Core/BP_UmbraGameMode.BP_UmbraGameMode_C'))
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(9300,1400,21000),u.Rotator(pitch=-90,yaw=0,roll=0))
    assert level.save_current_level()
    report.update(result='passed',floor_cells=len(cells),floor_actors=floor_count,wall_actors=count,
                  rooms=ROOMS,corridors=CORRIDORS,pillars=PILLARS,
                  actors=len(actors.get_all_level_actors()),navigation_bounds=str(nav[0].get_actor_bounds(False)))
except Exception:
    report.update(result='failed',error=traceback.format_exc())
    u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
