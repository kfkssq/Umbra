"""Presentation-only lighting and empty GameMode for the isolated review map."""
import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/Enemies/CaveTroll/Review/L_CaveTrollGolemReview')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',u.GameModeBase)
all_actors=A.get_all_level_actors()
for a in all_actors:
    sky=a.get_component_by_class(u.SkyLightComponent)
    if sky:
        sky.set_mobility(u.ComponentMobility.MOVABLE);sky.set_intensity(3.);sky.recapture_sky()
if not any(a.get_actor_label()=='ReviewKey' for a in all_actors):
    a=A.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-30,yaw=-140))
    a.set_actor_label('ReviewKey')
    c=a.get_component_by_class(u.DirectionalLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(12.)
assert L.save_current_level()
