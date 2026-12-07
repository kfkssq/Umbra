"""Enable post-ascent selection on slot 5 through the matching UE Editor."""
import unreal as u
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
m=u.load_asset('/Game/Skills/TargetingPrototype/M_TargetCircle')
assert d and m and d.sky_recovery
d.set_editor_properties(dict(recovery_aim_after_ascent=True,target_indicator_material=m,resource_cost=0.,
    description='上指并在赤焰中飞升；鼠标选择任意距离的有效落点，左键确认后怒吼并从天而降，落地引发熔岩冲击并恢复生命。右键取消。'))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
u.log('RECOVERY_TARGETING_CONFIGURED')
