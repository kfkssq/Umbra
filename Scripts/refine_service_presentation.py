"""Update only service presentation defaults and their placed instances through UE."""
import unreal as u, json, traceback
from pathlib import Path
out = Path(u.Paths.project_saved_dir()) / 'ServicePresentation'
out.mkdir(exist_ok=True)
report = {}
try:
    level = u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert level.load_level('/Game/Maps/L_Prototype')
    merchant = u.load_asset('/Game/Blueprints/Services/BP_GideonMerchant')
    anvil = u.load_asset('/Game/Blueprints/Services/BP_InteractiveAnvil')
    icon = u.load_asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/BonusIcons/TransparentVersion/Chat_eq_icon_nb')
    assert merchant and anvil and icon
    mc = u.get_default_object(merchant.generated_class())
    mc.set_editor_property('conversation_icon', icon)
    mc.set_editor_property('conversation_yaw_offset', -90.0)
    ac = u.get_default_object(anvil.generated_class())
    def configure_anvil(a):
        a.set_editor_property('block_prop_walking', True)
        mesh = a.prop_mesh
        bounds = mesh.static_mesh.get_bounds()
        mesh.set_relative_scale3d(u.Vector(1.5, 1.5, 1.5))
        mesh.set_relative_location(u.Vector(0, 0, (bounds.box_extent.z - bounds.origin.z)*1.5), False, False)
        mesh.set_editor_property('can_character_step_up_on', u.CanBeCharacterBase.ECB_NO)
        blocker = a.prop_blocker
        blocker.set_relative_location(bounds.origin, False, False)
        blocker.set_box_extent(bounds.box_extent, True)
        blocker.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
        blocker.set_editor_property('can_character_step_up_on', u.CanBeCharacterBase.ECB_NO)
    configure_anvil(ac)
    for bp in [merchant, anvil]:
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        tags = [str(t) for t in a.tags]
        if 'UmbraService_Anvil' in tags: configure_anvil(a)
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(), 'RebuildNavigation')
    assert level.save_current_level()
    report['result'] = 'passed'
except Exception:
    report.update(result='failed', error=traceback.format_exc())
    u.log_error(report['error'])
finally:
    (out/'configuration.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    u.SystemLibrary.quit_editor()
