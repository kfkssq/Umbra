"""Promote approved pull gait into existing enemy graphs; preserve other skill tuning."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary;L=u.UmbraEnemyRecoveryEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview';out.mkdir(exist_ok=True)
directions=['Bwd','BwdLeft','Left','FwdLeft','Fwd','FwdRight','Right','BwdRight','Bwd']
report={'enemies':[]}
for kind in ['DarkKnight','Skeleton']:
    folder='/Game/Enemies/'+kind+'/Animation/Pull'
    if kind=='Skeleton':
        for direction in dict.fromkeys(directions):
            dest=folder+'/A_SK_Pull_'+direction
            if not E.does_asset_exist(dest):
                assert E.duplicate_asset('/Game/Enemies/Skeleton/Review/Pull/A_SK_Pull_'+direction,dest)
            assert E.save_loaded_asset(u.load_asset(dest),False)
        clips=[u.load_asset(folder+'/A_SK_Pull_'+d) for d in directions]
    else:
        clips=[u.load_asset('/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Animations/Anim_DKM_Walk_Alert_'+d) for d in directions]
    path=folder+'/BS_PullDirections'
    space=u.load_asset(path) if E.does_asset_exist(path) else L.create_pull_review_blend_space(clips,path)
    bp=u.load_asset('/Game/Enemies/'+kind+'/Animation/ABP_'+kind)
    assert space and bp and L.configure_pull_review_graph(bp,space)
    for suffix in ['Normal','Elite']:
        name=('Knight' if kind=='DarkKnight' else kind)+suffix
        enemy=u.load_asset('/Game/Enemies/'+kind+'/BP_'+name);assert enemy
        control=u.get_default_object(enemy.generated_class()).get_component_by_class(u.UmbraEnemyControlComponent)
        control.set_editor_property('bSmoothPull',True)
        u.BlueprintEditorLibrary.compile_blueprint(enemy)
        assert E.save_loaded_asset(enemy,False)
        report['enemies'].append(name)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
keys=['recovery_pull_speed','recovery_pull_acceleration','recovery_pull_duration','recovery_pull_radius','recovery_pull_stop_radius']
report['before']={k:d.get_editor_property(k) for k in keys}
d.set_editor_properties(dict(recovery_pull_speed=250.,recovery_pull_acceleration=450.))
assert E.save_loaded_asset(d,False)
report['after']={k:d.get_editor_property(k) for k in keys}
(out/'production.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('RECOVERY_PULL_CONFIGURED')
