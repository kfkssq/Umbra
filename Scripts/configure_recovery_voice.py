"""Update slot 5 description after moving its roar to accepted landing confirmation."""
import unreal as u
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');assert d
d.set_editor_property('description','上指并在赤焰中飞升；鼠标选择任意距离的有效落点，左键确认后怒吼并从天而降，落地引发熔岩冲击并恢复生命。右键取消。')
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
u.log('RECOVERY_VOICE_DESCRIPTION_SAVED')
