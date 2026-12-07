"""Enable the no-damage AI review without regenerating calibrated animations."""
import unreal as u
E=u.EditorAssetLibrary
bp=E.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss')
assert bp
c=u.get_default_object(bp.generated_class())
c.set_editor_property('behavior_test_only',True)
c.set_editor_property('ai_behavior_enabled',True)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert E.save_loaded_asset(bp)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
bosses=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss)]
assert len(bosses)==1
b=bosses[0]
b.set_editor_property('behavior_test_only',True)
b.set_editor_property('ai_behavior_enabled',True)
assert len(b.get_editor_property('attacks'))==6
assert level.save_current_level()
u.log('BOSS_BEHAVIOR_CONFIG_PASSED')
