# 角色页姓名与角色切换镜头朝向

2026-12-05，修复范围为Greystone角色页显示名，以及角色切换前后镜头转向同步。

## 名称来源

原 `UUmbraHeroInfo::RefreshIdentity` 直接使用 `PlayerState.GetPlayerName()`，这是会话玩家名，不是角色身份。新增 `AUmbraPlayerState.CharacterDisplayName`（Character Identity分类），Greystone的 `/Game/Blueprints/Player/BP_UmbraPlayerState` 配置为 `Greystone`。共享HeroInfo先读该字段，未配置的角色继续回退会话玩家名；不修改引擎PlayerName、账号身份、职业名或角色战斗配置。

Designer仍拥有 `CharacterNameText` 的字体、颜色、位置；运行时每0.2秒刷新文字。名称应通过PlayerState蓝图类默认的CharacterDisplayName调整，手动编辑TextBlock文字会被覆盖。使用相同HeroInfo的嵌入页面也遵循此规则。

作者入口 `Scripts/configure_greystone_display_name.py` 只设置并保存该PlayerState蓝图的显示名，未重建角色页面WBP。

## 镜头来源

中键水平拖动直接改变当前角色 `CameraBoom` 的世界旋转。该弹簧臂使用绝对旋转且不读取ControlRotation，旧切换逻辑只传递角色ActorTransform，因此新角色的弹簧臂回到默认Yaw。

`AUmbraPlayerController::SwitchToCharacter` 在新角色成功生成后、Possess之前，将旧CameraBoom的世界旋转传给新CameraBoom。既有拒绝条件、回滚、缩放档位处理和各角色相机参数不变；不把角色朝向用作镜头朝向。失败时不修改旧角色的弹簧臂。

## 验证入口

`Scripts/smoke_character_identity_camera.py` 打开实际角色页读取Greystone/战士文字，经真实中键与MouseX输入旋转，四次往返切换后检查弹簧臂、CameraComponent及PlayerCameraManager的Yaw一致，并检查再次打开角色页的名称以及无效切换不改变镜头。测试数值和输入仅在PIE内生效。

最终验证：UE5.8.2 `UmbraEditor Win64 Development` 完整构建通过（`Saved/CharacterIdentityCamera/build.log`，195.11秒）；Greystone PlayerState由UE编译保存，作者报告 `authoring.json`。独立PIE的34项检查全部通过（`pie.json`、`pie-final.log`），四次切换后的实际镜头Yaw为90、-60、-120、30度，与切换前一致，跨180度情况正常；无效索引拒绝后朝向不变。已目视核对最终角色页截图 `greystone-returned.png` 的Greystone/战士文字，原会话名保持系统生成值。测试退出时恢复PIE设置并正常关闭编辑器。

首轮同帧按下中键并注入轴值，按键状态尚未提交，测试未触发旋转；改为分帧输入并移除测试调试面板后通过。首张 `greystone-name.png` 因截图异步执行时菜单已关闭，不作为角色页视觉证据。共用HeroInfo的锻造测试名称预期已同步，但本轮未重跑锻造专项；未验证多人（角色切换本身限制Standalone）、打包、多DPI、阻挡生成/夺取控制失败回滚或完整Automation套件。日志存在既有Automation Condition failed，不宣称启动日志零错误。
