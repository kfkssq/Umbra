"""Configure gameplay reactions without changing damage, audio, targeting or original assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyDevelopment'
C=u.UmbraHitControl;P=u.UmbraReactionPhase
leap=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');recovery=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
assert leap and recovery
fall=u.HitReactionConfig() if hasattr(u,'HitReactionConfig') else u.UmbraHitReactionConfig()
fall.set_editor_properties(dict(control=C.KNOCKDOWN,require_empty_poise=True,downed_hold=max(.8,leap.rock_crack_delay+leap.rock_crack_duration)))
launch=u.UmbraHitReactionConfig(control=C.LAUNCH,require_empty_poise=True,continue_own_knockdown=True,horizontal_speed=leap.rock_launch_horizontal,vertical_speed=leap.rock_launch_vertical)
none=u.UmbraHitReactionConfig(control=C.NONE,consumes_poise=False)
leap.set_editor_property('hit_reaction_phases',{P.ROCK_IMPACT:fall,P.ROCK_CRACK:none,P.ROCK_BURST:launch})
fall5=u.UmbraHitReactionConfig(control=C.KNOCKDOWN,require_empty_poise=True,downed_hold=max(.8,recovery.recovery_eruption_delay))
launch5=u.UmbraHitReactionConfig(control=C.LAUNCH,require_empty_poise=True,continue_own_knockdown=True,horizontal_speed=0.,vertical_speed=recovery.recovery_launch_vertical,consumes_poise=False)
recovery.set_editor_property('hit_reaction_phases',{P.RECOVERY_LANDING:fall5,P.RECOVERY_ERUPTION:launch5})
for a in [leap,recovery]:assert u.EditorAssetLibrary.save_loaded_asset(a,False)
bp=u.load_asset('/Game/Enemies/DarkKnight/BP_Enemy_DarkKnight');cdo=u.get_default_object(bp.generated_class())
cdo.get_component_by_class(u.UmbraEnemyControlComponent).set_editor_property('use_poise_reactions',True)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'phase-config.json').write_text(json.dumps({'skill3':str(leap.hit_reaction_phases),'skill5':str(recovery.hit_reaction_phases)},indent=2))
u.log('ENEMY_CONTROL_PHASES_CONFIGURED')
