import unreal as u
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
pp = next((a for a in actors.get_all_level_actors() if isinstance(a,u.PostProcessVolume)),None)
if not pp:
    pp=actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector())
pp.set_editor_property('unbound',True)
settings=pp.get_editor_property('settings')
for key,value in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
    override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,
    override_auto_exposure_bias=True,auto_exposure_bias=0).items():
    settings.set_editor_property(key,value)
pp.set_editor_property('settings',settings)
for actor in actors.get_all_level_actors():
    if isinstance(actor,u.Light):
        actor.light_component.set_mobility(u.ComponentMobility.MOVABLE)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(u.Vector(150,-170,130),u.Rotator(-24,132,0))
level.save_current_level()
