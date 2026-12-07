# 燃烧状态 UI

> 2026-11-26 后续实施已将敌人燃烧改为元素结算 + 魔法耐受为空门控；下面技能 BurningDuration 为历史路径。当前规则与配置见 [元素异常状态](ElementalStatuses.md)。

2026-11-18：首轮只接入状态与敌人提示，不增加燃烧 DOT、角色粒子或新音效。2026-11-26 提示位置改为屏幕顶部居中。

## 触发与时长

- 技能 2（DA_SwordStorm）与技能 5（DA_StoneRecovery，包括既有岩浆伤害）在真实 GAS 伤害结算后赋予燃烧。
- 技能 6（DA_BattleFocus）存续时，装备主手单手剑或双手剑的普通攻击命中赋予燃烧。检查实际活动 GE 与装备快照，不依赖音效或特效 Actor。
- 必须有正的、未被护盾完全吸收的结算伤害，且目标结算后仍存活。零伤害、未命中和致死命中不新建状态；致死伤害移除已有燃烧。
- `UUmbraSweepDefinition.BurningDuration` 单位为秒，C++ 默认 0（关闭），上述三个 DA 配置为 3。DA 覆盖 C++ 默认；显式运行 `Scripts/configure_burning_status_ui.py` 会将这三个 DA 重设为 3 秒。
- `UUmbraBurningEffect` 是无伤害 Modifier 的持续 GE，按目标聚合，最多一层，重复命中刷新持续时间。`State.Burning` 随 GE 授予并在到期时移除；不使用 UI 本地计时器。

## WBP 接入

`/Game/UI/HUD/WBP_EnemyTargetPanel` 复用 `Buffs → ScaleBox_0 → HorizontalBox_2` 的既有布局及 `W_Buff.item_icon`。其余三个示例槽折叠，只显示状态图标，不显示旁边的文字。

面板类默认值 `Presentation | Status | BurningIcon` 引用既有 `/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_fire`；不修改供应商素材。外层 `NameplateViewport` 使用 `ScaleToFitX`，`MainSizeBox` 左上对齐。HUD 的槽位为 360×160，状态栏增加的高度向下展开，不参与整块面板的缩放计算。

`UUmbraEnemyHealthBar` 监听当前目标 ASC 的 `State.Burning` 新增/移除事件，把 `bBurning` 传入现有 ViewState；切换目标和生命周期解绑沿用血量监听流程。面板根据状态控制整栏显隐，保留无目标/死亡隐藏规则。扩展其他状态时需增加真实 GAS 状态和对应 UI 映射，不能直接把示例槽显示出来。

## 本轮边界

按用户要求不运行自动化、PIE、视觉或多人验证。必要的 C++ 编译与编辑器资产保存仅用于完成接入，不代表运行时验收通过。

本轮执行结果：UE 5.8.2 UmbraEditor Win64 Development编译成功；编辑器运行配置脚本成功并保存WBP及三个DA（Saved/BurningUIConfigure.log，0错误、2条既有Python字段同名警告）。未额外回读资产或运行任何测试，运行表现仍待后续验收。

## 状态栏尺寸修正

原因：原外层ScaleToFit把新增状态栏高度一起压入HUD固定100高的槽位，使血条、头像和图标整体缩小。已在编辑器将WBP改为按宽度缩放并顶部对齐，移除BurningLabel。修正入口为Scripts/fix_burning_status_layout.py；完整配置脚本也应用该修正，原生作者函数同步更新。仅执行资产读取定位与编辑器保存；按用户要求未运行构建、自动化、PIE或视觉验证。

## 2026-11-26 顶部居中与状态框截断

实际资产回读确认旧 HUD 槽位只有 360×100。UE 5.8 `SScaleBox::OnPaint` 在 `ScaleToFitX + Inherit` 下仍主动按分配区域裁剪；之前允许状态栏向下展开的处理没有为它增加槽位高度，因此超出 100 的部分被切掉。

当前配置入口：`/Game/UI/HUD/WBP_CombatHUD` → `EnemyTargetPanel` Canvas Slot。Anchors=(0.5,0)、Alignment=(0.5,0)、Position=(0,24)、Size=(360,160)、AutoSize=false，单位为 UMG 逻辑单位。宽度与原缩放保持一致，高度预留状态栏；顶部锚点随视口宽度居中。`Scripts/fix_burning_status_layout.py` 通过编辑器重设这些值并保存 HUD；`configure_burning_status_ui.py` 调用它，显式重跑将覆盖 Designer 手工修改。运行时没有布局数值覆盖。

复查：悬停敌人，检查顶部居中；显示燃烧状态后检查四边完整；移开鼠标确认整个面板隐藏。若扩展多行状态，需重新核对槽位高度，不能只关闭裁剪掩盖尺寸冲突。
