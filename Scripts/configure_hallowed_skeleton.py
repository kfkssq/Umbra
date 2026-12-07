"""Author a new map using HallowedDepths modules. Does not modify source packs or labs."""
import unreal as u,json,sys,math,traceback,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from hallowed_skeleton_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSkeleton';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
r={'result':'running','map':MAP,'assets_used':[]}
def mesh(name):
    path='/Game/Asset/HallowedDepths/Meshes/Modules/'+name
    obj=u.load_asset(path);assert obj,path
    r['assets_used'].append(path);return obj
def place(label,m,center,yaw=0,scale=(1,1,1),collision=True):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw))
    a.static_mesh_component.set_static_mesh(m)
    a.set_actor_scale3d(u.Vector(*scale))
    b=m.get_bounds();o=b.origin;theta=math.radians(yaw)
    ox=o.x*scale[0];oy=o.y*scale[1]
    a.set_actor_location(u.Vector(center[0]-ox*math.cos(theta)+oy*math.sin(theta),center[1]-ox*math.sin(theta)-oy*math.cos(theta),center[2]-o.z*scale[2]),False,False)
    a.set_actor_label(label);a.set_folder_path('Skeleton/'+label.split('_')[0])
    a.static_mesh_component.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
    return a
try:
    grid=cells()
    assert not E.does_asset_exist(MAP),'Refusing to overwrite existing dungeon'
    vendor=Path(u.Paths.project_content_dir()).resolve()/'Asset/HallowedDepths'
    baseline={str(p.relative_to(vendor)):hashlib.sha256(p.read_bytes()).hexdigest() for p in vendor.rglob('*') if p.is_file()}
    (out/'vendor-before.json').write_text(json.dumps(baseline),encoding='utf8')
    assert level.new_level_from_template(MAP,'/Game/Dungeons/AshenMonastery/Maps/L_AshenMonastery_Greybox')
    # Retain only the already built brush, Recast and engine world bookkeeping from the copied map.
    for a in actors.get_all_level_actors():
        if isinstance(a,(u.StaticMeshActor,u.PlayerStart,u.TargetPoint,u.Light,u.SkyLight,u.PostProcessVolume,u.UmbraARPGEnemyCharacter,u.UmbraEnemySpawner)):
            actors.destroy_actor(a)
    floor=mesh('SM_Floor_Crypt_Var_01');wall=mesh('SM_Wall_Chamber_Var_01')
    column=mesh('SM_Column_Crypt_Var_01');tomb=mesh('SM_Tomb_Crypt_Damage_Var_01');candle=mesh('SM_Candle_Wall_Crypt_Var_01')
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    for i,j in sorted(grid):place('Floor_%d_%d'%(i,j),floor,((i+.5)*CELL,(j+.5)*CELL,-floor.get_bounds().box_extent.z))
    # Continuous hidden support below the decorative floor avoids sub-centimetre module seams.
    for j in sorted({j for i,j in grid}):
        for x0,x1 in runs(i for i,y in grid if y==j):
            a=place('Support_%d_%d'%(x0,j),cube,((x0+x1)*CELL/2,(j+.5)*CELL,-25),scale=((x1-x0)*CELL/100,CELL/100,.4))
            a.set_actor_hidden_in_game(True)
    edges={}
    for i,j in grid:
        for dx,dy,axis,line,v,sign in [(1,0,'X',i+1,j,1),(-1,0,'X',i,j,-1),(0,1,'Y',j+1,i,1),(0,-1,'Y',j,i,-1)]:
            if (i+dx,j+dy) not in grid:edges.setdefault((axis,line,sign),set()).add(v)
    wall_count=0
    for (axis,line,sign),values in sorted(edges.items()):
        for lo,hi in runs(values):
            pos=lo*CELL
            while pos<hi*CELL:
                length=min(600,hi*CELL-pos);along=pos+length/2
                # Sink full-height modules for a fixed 140 cm cutaway; no flattened wall texture.
                center=(line*CELL+sign*200,along,-160) if axis=='X' else (along,line*CELL+sign*200,-160)
                place('Wall_%04d'%wall_count,wall,center,yaw=90 if axis=='X' else 0,scale=(length/600,1,1))
                # Straight map-local boundary makes collision independent of decorative recesses.
                c=(line*CELL+sign*20,along,70) if axis=='X' else (along,line*CELL+sign*20,70)
                sizes=(.4,length/100,1.4) if axis=='X' else (length/100,.4,1.4)
                a=place('Boundary_%04d'%wall_count,cube,c,scale=sizes);a.set_actor_hidden_in_game(True)
                wall_count+=1;pos+=length
    for i,(x,y) in enumerate(PILLARS):place('Pillar_%02d'%i,column,(x,y,150),scale=(.5,.5,.5))
    for n,x,y,sx,sy in ROOMS:
        marker=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(x,y,100));marker.set_actor_label(n);marker.set_folder_path('Skeleton/Rooms');marker.set_editor_property('tags',['DungeonRoom',n])
        for side in [-1,1]:
            px=x+side*(sx/2-280);py=y+sy/2-280
            place('Tomb_'+n+str(side),tomb,(px,py,28))
            place('Candle_'+n+str(side),candle,(px,py-120,80))
        # One broad fill per room; shadowless local lights avoid the source scene's overlap problem.
        light=actors.spawn_actor_from_class(u.PointLight,u.Vector(x,y,650))
        light.set_actor_label('Light_'+n);light.set_folder_path('Skeleton/Lighting')
        light.light_component.set_editor_properties({'intensity':3500.,'attenuation_radius':max(sx,sy)*.65,'cast_shadows':False,'light_color':u.Color(255,190,125,255)})
    # Distinct markers identify the future shortcut gate and the Boss threshold without blocking either.
    for label,pos in [('Shortcut_Gate_Placeholder',(400,4000,100)),('Boss_Gate_Placeholder',(15200,4000,100))]:
        a=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(*pos));a.set_actor_label(label);a.set_folder_path('Skeleton/FutureGates')
    actors.spawn_actor_from_class(u.PlayerStart,u.Vector(0,0,110)).set_actor_label('PlayerStart_Entrance')
    for a in actors.get_all_level_actors():
        if isinstance(a,u.NavMeshBoundsVolume):
            a.set_actor_location(u.Vector(9200,600,200),False,False);a.set_actor_scale3d(u.Vector(22000/3800,12400/3800,2));a.set_actor_label('Skeleton_NavigationBounds')
        if isinstance(a,u.RecastNavMesh):a.set_editor_properties({'runtime_generation':u.RuntimeGenerationType.DYNAMIC,'force_rebuild_on_load':True})
    sun=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(9000,0,2000),u.Rotator(pitch=-65,yaw=-30))
    sun.light_component.set_editor_property('intensity',2.)
    sky=actors.spawn_actor_from_class(u.SkyLight,u.Vector(9000,0,2000));sky.light_component.set_editor_property('intensity',.6)
    pp=actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_editor_property('unbound',True)
    s=pp.get_editor_property('settings')
    s.set_editor_properties({'override_auto_exposure_method':True,'auto_exposure_method':u.AutoExposureMethod.AEM_MANUAL,'override_auto_exposure_bias':True,'auto_exposure_bias':9.,'override_bloom_intensity':True,'bloom_intensity':.15,'override_motion_blur_amount':True,'motion_blur_amount':0.})
    pp.set_editor_property('settings',s)
    editor.get_editor_world().get_world_settings().set_editor_property('default_game_mode',u.load_class(None,'/Game/Blueprints/Core/BP_UmbraGameMode.BP_UmbraGameMode_C'))
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(9200,600,16500),u.Rotator(pitch=-90,yaw=0))
    assert level.save_current_level()
    r.update(result='passed',floor_tiles=len(grid),wall_segments=wall_count,rooms=ROOMS,corridors=CORRIDORS,actors=len(actors.get_all_level_actors()))
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'authoring.json').write_text(json.dumps(r,indent=2),encoding='utf8')
