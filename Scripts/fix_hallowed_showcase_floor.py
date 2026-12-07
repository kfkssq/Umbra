"""Fix observed floor holes and reversed end masonry in the spatial pass."""
import unreal as u,json,math
from pathlib import Path
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatShowcase')
rooms=[('01_Preparation',0,1600,1800),('02_Basic',2600,2000,2000),('03_Group',5400,2400,2400),('04_Elite',8400,2400,2400),('05_Antechamber',10600,800,1200),('06_Boss',12800,2400,2800)]
src=list(A.get_all_level_actors());assert not any(a.get_actor_label()=='ContinuousWalkFoundation' for a in src)
for a in src:
    label=a.get_actor_label()
    if label in ['ChamberFloor','PassageFloor']:A.destroy_actor(a);continue
    if isinstance(a,u.DecalActor) and str(a.get_folder_path()).startswith('Showcase/01_Preparation'):A.destroy_actor(a);continue
    if label.endswith('_EndMasonry'):
        room=next(r for r in rooms if label.startswith(r[0]));o,e=a.get_actor_bounds(False)
        if o.x>room[1]:
            rot=a.get_actor_rotation();rot.yaw+=180;a.set_actor_rotation(rot,True)
            after,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+o-after,False,False)
floor=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Crypt_Var_01')
cube=u.load_asset('/Engine/BasicShapes/Cube');b=floor.get_bounds();o=b.origin;e=b.box_extent
def tile(x,y):
    a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x-o.x,y-o.y,-e.z-o.z))
    a.static_mesh_component.set_static_mesh(floor);a.set_actor_label('OriginalSizeFloorTile');a.set_folder_path('Showcase/Foundation/Surface')
def foundation(cx,length,width):
    a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(cx,0,-25));a.static_mesh_component.set_static_mesh(cube)
    a.set_actor_scale3d(u.Vector(length/100,width/100,.5));a.set_actor_hidden_in_game(True);a.set_is_temporarily_hidden_in_editor(True)
    a.set_actor_label('ContinuousWalkFoundation');a.set_folder_path('Showcase/Foundation/Collision')
cells=set()
for _,cx,length,width in rooms:
    for x in range(math.floor((cx-length/2-200)/400),math.ceil((cx+length/2+200)/400)):
        for y in range(math.floor((-width/2-500)/400),math.ceil((width/2+500)/400)):cells.add((x,y))
    foundation(cx,length+400,width+800)
for left,right in zip(rooms,rooms[1:]):
    start=left[1]+left[2]/2;end=right[1]-right[2]/2
    for x in range(math.floor(start/400),math.ceil(end/400)):
        for y in [-2,-1,0,1]:cells.add((x,y))
    foundation((start+end)/2,end-start+300,1000)
for x,y in sorted(cells):tile((x+.5)*400,(y+.5)*400)
assert L.save_current_level()
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedShowcase/floor-fix.json').write_text(json.dumps(dict(tiles=len(cells),mesh_bounds=str(b))))
u.SystemLibrary.quit_editor()
