"""Assemble native-height samples from inspected source wall bays. Never save source assets."""
import unreal as u,json,sys,math,hashlib,traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from hallowed_samples_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSamples';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
r={'map':MAP,'samples':[]}
def mesh_center(m,pos,yaw=0,label='Mesh'):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw));a.static_mesh_component.set_static_mesh(m)
    b=m.get_bounds();o=b.origin;t=math.radians(yaw)
    a.set_actor_location(u.Vector(pos[0]-o.x*math.cos(t)+o.y*math.sin(t),pos[1]-o.x*math.sin(t)-o.y*math.cos(t),pos[2]-o.z),False,False)
    a.set_actor_label(label);a.set_folder_path(folder);return a
def clone(source,pivot,target,yaw,label):
    # Explicit actor/component construction avoids editor clipboard duplication (unsafe in commandlets).
    a=actors.spawn_actor_from_class(source.get_class(),u.Vector());assert a,source.get_name()
    a.set_actor_scale3d(source.get_actor_scale3d())
    if isinstance(source,u.StaticMeshActor):
        sc=source.static_mesh_component;dc=a.static_mesh_component
        dc.set_static_mesh(sc.static_mesh)
        for i in range(sc.get_num_materials()):dc.set_material(i,sc.get_material(i))
        dc.set_collision_profile_name(sc.get_collision_profile_name())
    if isinstance(source,u.PointLight):
        for key in ['intensity','intensity_units','light_color','use_temperature','temperature','attenuation_radius','cast_shadows']:
            a.light_component.set_editor_property(key,source.light_component.get_editor_property(key))
    if isinstance(source,u.DecalActor):
        sc=source.get_component_by_class(u.DecalComponent);dc=a.get_component_by_class(u.DecalComponent)
        for key in ['decal_material','decal_size','sort_order','fade_screen_size']:dc.set_editor_property(key,sc.get_editor_property(key))
    pos=source.get_actor_location();rot=source.get_actor_rotation();t=math.radians(yaw);x=pos.x-pivot[0];y=pos.y-pivot[1]
    a.set_actor_location(u.Vector(target[0]+x*math.cos(t)-y*math.sin(t),target[1]+x*math.sin(t)+y*math.cos(t),target[2]+pos.z-pivot[2]),False,False)
    a.set_actor_rotation(u.Rotator(pitch=rot.pitch,yaw=rot.yaw+yaw,roll=rot.roll),True)
    a.set_actor_label(label);a.set_folder_path(folder);return a
try:
    exists=E.does_asset_exist(MAP)
    assert not exists or not (out/'authoring.json').exists(),'Refusing to overwrite existing authored samples'
    vendor=Path(u.Paths.project_content_dir()).resolve()/'Asset/HallowedDepths'
    (out/'vendor-before.json').write_text(json.dumps({str(p.relative_to(vendor)):hashlib.sha256(p.read_bytes()).hexdigest() for p in vendor.rglob('*') if p.is_file()}),encoding='utf8')
    assert level.load_level(MAP) if exists else level.new_level_from_template(MAP,'/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
    assert not any('_Bay' in a.get_actor_label() and a.get_actor_label().startswith('01_Straight') for a in actors.get_all_level_actors()),'Refusing to overwrite saved sample work'
    sources={a.get_name():a for a in actors.get_all_level_actors()}
    # Source wall bay: arch/niche shell, backing wall, carved trims, sconces, rubble and tomb fragment.
    bay_names=['Cube19_4','Cube19_39','StaticMeshActor_17','StaticMeshActor_18','StaticMeshActor_19','StaticMeshActor_716','Cube19_730','StaticMeshActor_731','StaticMeshActor_713','CandleFire_BP_C_252']
    assert all(n in sources for n in bay_names)
    bay=[sources[n] for n in bay_names]
    for a in list(sources.values()):
        if isinstance(a,(u.PlayerStart,u.UmbraARPGEnemyCharacter,u.UmbraEnemySpawner)):actors.destroy_actor(a)
        else:a.set_folder_path('00_ApprovedReference')
    floor=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Crypt_Var_01')
    door=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Door_Open_Chamber_Var_01')
    slab=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Chamber_Var_01')
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    for sample in SAMPLES:
        folder=sample['id'];grid=cells(sample);count=0
        for i,j in sorted(grid):
            mesh_center(floor,((i+.5)*400,(j+.5)*400,-floor.get_bounds().box_extent.z),label=folder+'_Floor')
        for x,y,sx,sy in sample['rects']:
            a=mesh_center(cube,(x,y,-25),label=folder+'_Underfloor');a.set_actor_scale3d(u.Vector(sx/100,sy/100,.4));a.set_actor_hidden_in_game(True)
        for i,j in sorted(grid):
            for dx,dy,axis,line,along,yaw in [(1,0,'X',(i+1)*400,(j+.5)*400,-90),(-1,0,'X',i*400,(j+.5)*400,90),(0,1,'Y',(j+1)*400,(i+.5)*400,0),(0,-1,'Y',j*400,(i+.5)*400,180)]:
                if (i+dx,j+dy) in grid:continue
                if any(axis==pa and line==pl and abs(along-pc)<400 for pa,pl,pc in sample['ports']):continue
                target=(line,along,0) if axis=='X' else (along,line,0)
                for source in bay:clone(source,(217.966842651367,250,0),target,yaw,folder+'_Bay%02d_'%count+source.get_actor_label())
                # Copy the author's warm sconce light; restrict its reach to one/two bays.
                light=clone(sources['PointLight_4'],(217.966842651367,250,0),target,yaw,folder+'_Sconce%02d'%count)
                light.light_component.set_editor_property('attenuation_radius',650.)
                light.light_component.set_editor_property('cast_shadows',False)
                count+=1
        for index,(axis,line,along) in enumerate(sample['ports']):
            x,y=(line,along) if axis=='X' else (along,line)
            a=mesh_center(door,(x,y,door.get_bounds().box_extent.z),yaw=0 if axis=='X' else 90,label=folder+'_Portal%02d'%index)
            # Source door-frame simple hull spans its aperture. This visual sample keeps the opening traversable.
            a.set_actor_enable_collision(False)
            marker=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(x,y,50));marker.set_actor_label(folder+'_Socket%02d'%index);marker.set_folder_path(folder+'/Sockets')
            marker.set_editor_property('tags',['ModuleSocket','Width800'])
        x,y=sample['view']
        marker=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(x,y,100));marker.set_actor_label(folder+'_ReviewPoint');marker.set_folder_path(folder+'/Views')
        camera=actors.spawn_actor_from_class(u.CameraActor,u.Vector(x-1000,y-1100,1400),u.Rotator(pitch=-43,yaw=47));camera.set_actor_label(folder+'_ReviewCamera');camera.set_folder_path(folder+'/Views')
        # Ground wear uses existing source decals, kept separate from reusable structural bays.
        for k in range(2 if 'Hall' not in folder else 4):
            src=sources['DecalActor_23' if k%2==0 else 'DecalActor_18'];pos=src.get_actor_location()
            clone(src,(pos.x,pos.y,pos.z),(x+(k-1)*230,y+(k%2)*110,12),k*90,folder+'_GroundWear')
        if folder in ['04_TombRoom','05_WideHall']:
            # A low memorial slab is a floor module, not a rescaled wall or a fabricated new prop.
            px=x+350;py=y+450
            mesh_center(slab,(px,py,40-slab.get_bounds().box_extent.z),label=folder+'_MemorialPlatform')
            for k in range(3):
                src=sources['StaticMeshActor_713'];pos=src.get_actor_location()
                clone(src,(pos.x,pos.y,pos.z),(px+(k-1)*120,py,50),90,folder+'_MemorialFragment')
            # Retain a small hanging ivy patch at the rear wall, outside the central fight space.
            src=sources['StaticMeshActor_58'];pos=src.get_actor_location()
            clone(src,(pos.x,pos.y,pos.z),(x+200,y+(800 if folder=='04_TombRoom' else 1200),490),180,folder+'_RearIvy')
        r['samples'].append(dict(id=folder,wall_bays=count,floor_tiles=len(grid),ports=sample['ports']))
    folder='01_Straight'
    a=actors.spawn_actor_from_class(u.PlayerStart,u.Vector(*SAMPLES[0]['spawn'],110));a.set_actor_label('PlayerStart_Samples');a.set_folder_path(folder)
    for a in actors.get_all_level_actors():
        if isinstance(a,u.NavMeshBoundsVolume):a.set_actor_location(u.Vector(9000,3500,200),False,False);a.set_actor_scale3d(u.Vector(28000/3800,16000/3800,2))
        if isinstance(a,u.RecastNavMesh):a.set_editor_properties({'runtime_generation':u.RuntimeGenerationType.DYNAMIC,'force_rebuild_on_load':True})
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(4900,-1000,1400),u.Rotator(pitch=-43,yaw=47))
    assert level.save_current_level()
    r.update(result='passed',source_bay_actors=bay_names,total_actors=len(actors.get_all_level_actors()))
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'authoring.json').write_text(json.dumps(r,indent=2),encoding='utf8')
