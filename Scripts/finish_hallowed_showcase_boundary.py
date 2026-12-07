"""Match backing masonry to chamber stone, and keep its ends behind authored walls."""
import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatShowcase')
material=u.load_asset('/Game/Asset/HallowedDepths/Materials/Instances/WallCryptConcrete/MI_WA_WallChamber')
lengths={'01_Preparation':1600,'02_Basic':2000,'03_Group':2400,'04_Elite':2400,'05_Antechamber':800,'06_Boss':2400}
for a in A.get_all_level_actors():
    if a.get_actor_label() not in ['MasonryBacking','PassageBacking']:continue
    a.static_mesh_component.set_material(0,material)
    if a.get_actor_label()=='MasonryBacking':
        name=str(a.get_folder_path()).split('/')[1]
        sc=a.get_actor_scale3d();sc.x=(lengths[name]-200)/100;a.set_actor_scale3d(sc)
assert L.save_current_level()
u.SystemLibrary.quit_editor()
