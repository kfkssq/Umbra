"""Map-only presentation pass after reviewing the complete route."""
import unreal as u,json
from pathlib import Path
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo')
all_actors=list(actors.get_all_level_actors())
assert not any(a.get_actor_label()=='Linear_ArenaFill_0' for a in all_actors),'Already applied'
for i,x in enumerate([-3900,-4800,-5700]):
    a=actors.spawn_actor_from_class(u.PointLight,u.Vector(x,0,650));a.set_actor_label('Linear_ArenaFill_'+str(i));a.set_folder_path('Linear/03_BossRoom_SourceChamber/Lighting')
    c=a.light_component;c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_editor_property('intensity',10.)
    c.set_editor_property('attenuation_radius',1700.);c.set_editor_property('cast_shadows',False);c.set_light_color(u.LinearColor(.65,.74,1,1))
# Original floor did not extend underneath the cell alcoves after widening. Fill only below it.
mesh=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Crypt_Var_01');b=mesh.get_bounds();count=0
for x in range(-6400,-3199,400):
    for y in [-1800,-1400,1400,1800]:
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x-b.origin.x,y-b.origin.y,-10-b.origin.z-b.box_extent.z))
        a.static_mesh_component.set_static_mesh(mesh);a.set_actor_label('Linear_AlcoveFloor');a.set_folder_path('Linear/03_BossRoom_SourceChamber/FloorSeams');count+=1
# The outdoor sky was never intended to be seen through a top-down cutaway.
for a in all_actors:
    if a.get_class().get_name()=='BP_Sky_Sphere_C':a.set_actor_hidden_in_game(True);a.set_is_temporarily_hidden_in_editor(True)
assert level.save_current_level()
(Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear/lighting.json').write_text(json.dumps(dict(fill_lights=3,alcove_floor_tiles=count)),encoding='utf8')
u.SystemLibrary.quit_editor()
