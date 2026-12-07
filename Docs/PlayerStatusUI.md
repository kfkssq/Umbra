# 角色状态提示

2026-11-18：用户确认接入已有 BattleFocus 愤怒/战意增益（当前技能 6），不为技能 3 跃击新增玩法。

## 状态来源

`UUmbraPlayerStatusBar` 从所属玩家 `AUmbraPlayerState` 的 ASC 查询实际 `UUmbraSkillFocusEffect`。每 0.1 秒只读刷新一次，增益存在且角色存活时显示，到期、移除、死亡或 ASC 尚未就绪时隐藏；控件销毁时清理定时器。没有独立的状态倒计时，也不依赖施法动画、音效或特效 Actor。持续时间仍由 `DA_BattleFocus.FocusDuration` 控制，本次不调整玩法参数。

## 资产与位置

- `/Game/UI/HUD/WBP_PlayerStatusBar`：父类为 `UUmbraPlayerStatusBar`，复制 Fantasy GUI 4 原有 `W_Buff` 的状态框控件树；图标使用同包 `fg4_icons_emblemLion` 狮首徽章。只显示图标，不加旁边文字。
- `RageIcon` 为 WBP 类默认值，可在 `Status | Presentation` 更换。40×40 的尺寸由 WBP `StatusSize` 控制，内部 ScaleBox 仅缩放这个独立状态框。
- `/Game/UI/HUD/WBP_PlayerHUDGroup`：在既有 `SizeBox_33` 内加入 `StatusAndVitalsCanvas`。原 `VB_SkillsAndVitals` 填充原位置，新的 `PlayerStatusBar` 位于 `(14,-45)`、尺寸40×40。
- 基于当前头像槽右边距 -6、技能栏顶部边距3，状态框与头像右缘、技能栏上沿各留8个UMG布局单位。沿用HUD整体锚点与DPI缩放；状态显隐不参与原技能/血条堆栈布局，不挤压或缩小头像与技能栏。
- 上述位置是编辑器初始配置，可直接在 WBP 调整。原生作者函数对已存在的状态栏不重设位置；入口为 `Scripts/configure_player_status_ui.py`。

## 本轮范围

仅增加读取实际增益的角色状态 UI，未改技能效果、持续时间、战斗规则。配置过程同时清理前次移除敌人 `BurningLabel` 后遗留的 Widget 变量 GUID。

按用户要求不运行自动化、PIE或运行时视觉验证。必要的编译和编辑器保存用于完成资产接入，不代表运行时验收通过。

本轮执行结果：UE5.8.2 UmbraEditor Win64 Development编译成功。编辑器脚本成功保存WBP_PlayerStatusBar、WBP_PlayerHUDGroup及敌人面板，日志Saved/PlayerStatusConfigure.log记录PLAYER_STATUS_UI_SAVED。加载敌人面板时先触发旧BurningLabel GUID残留ensure，因此该进程退出码为1；随后脚本删除残留记录并保存成功，不将此次日志描述为零错误。按用户要求未重新加载验证，也未执行Automation、PIE或视觉验收。新uasset已确认匹配现有Git LFS规则。
