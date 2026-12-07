# Gideon 商人与铁砧交互

2026-11-23。仅服务入口与角色表现；购物、出售、强化结算仍由后续规则实现，现有 UI 的禁用确认按钮保持不变。

## 场景与操作

- `/Game/Maps/L_Prototype`：`Gideon Merchant` 位于出生点附近 (320,-240,-0.5)，`Interactive Blacksmith Anvil` 位于 (320,20,-0.5)。唯一标签 `UmbraService_Gideon` / `UmbraService_Anvil` 防止配置脚本重复放置。
- 悬停：暖金色 Fresnel 边缘高亮与 `Cursor_Hand` 手形光标。不会作为敌人显示血条或选取为普通攻击目标；UI 遮挡、技能选点和角色菜单期间关闭服务悬停。
- 鼠标左键：距离过远先走近，进入 240 cm 范围后打开对应 UI；导航最多等待 15 秒，新的移动/攻击命令取消接近。
- Gideon 打开 `WBP_MerchantDialogue`；交易选项打开 `WBP_Shop`，强化选项打开 `WBP_WeaponUpgrade`，消息选项更新正文，告辞关闭。铁砧直接打开强化面板。Escape 或角色菜单键关闭服务面板；离开交互范围、失去角色或无法行动时关闭。
- 面板打开期间移动、普通攻击和技能输入受原菜单门控保护。它不暂停世界时间，不提供战斗无敌。
- 对话打开时收起 CombatHUD 和独立 SkillBar；告辞、Escape、自动关闭或转入交易/强化界面时恢复打开前各自的可见性。重复打开不覆盖已记录状态，不强制显示原本隐藏的 HUD。

## 所有权与配置

`AUmbraServiceActor`（`Source/Umbra/Interaction/`）为中立 Actor，拥有角色/道具 Mesh、待机和本地语音组件、服务 UI 类引用。没有敌人接口或 GAS 战斗逻辑。`UmbraPlayerControllerService.cpp` 负责本地鼠标命中、导航接近、面板生命周期及实例按钮绑定。

配置优先级为 C++ 默认 → `/Game/Blueprints/Services/BP_GideonMerchant` / `BP_InteractiveAnvil` 的 Blueprint 默认 → 允许 EditAnywhere 的场景实例覆盖。模型、材质、动画、语音、UI 引用全在 BP；UI 布局继续由原 WBP Designer 保存值控制。按钮按稳定控件名绑定，不改 UI 蓝图。对话标题使用服务对象 DisplayName；消息按钮只替换当前实例 DialogueBody。

- `InteractionRange`：240 cm，三维角色距离；原点在地面，包含玩家胶囊中心高度。
- `VoiceCooldown`：3 秒，播放中拒绝重复语音，无队列、无重叠。快速告辞可能跳过告别语音，避免打断招呼。
- `VoiceVolume`：0.7，仍经过项目音频总线；在交互客户端本地播放，避免俯视摄像机距离削弱对白。没有空闲广播或路过反复招呼。
- `IdleAnimation`：Gideon `Idle_Relaxed`，10.133 秒循环，同原始骨骼，编辑器检查无动画通知。不使用战斗 AnimBP。
- `GreetingVoice`：`Gideon_Emote_050`，原始对白文本 “Hello.”；`FarewellVoice`：`Gideon_Emote_010`，“Thank you.”；`ResponseVoice`：`Gideon_DraftLock_010`，“Alright.”。均来自包内 SoundWave，保留原文件。
- `M_ServiceHover`：附加 OverlayMaterial，只在悬停时启用金色边缘光。未改敌人/物品 CustomStencil 或全局描边后处理。
- `BP_ServiceOpened` / `BP_ServiceClosed`：Blueprint 表现扩展点。当前不触发权威交易，不可当作服务器经济校验接口。

## 来源

Gideon 是用户已导入的 Epic Paragon Gideon 包，原始路径 `/Game/ParagonGideon`；本次仅引用包内 Mesh、Skeleton、Idle_Relaxed 与三条语音，不迁移或重写原资产。许可沿用用户已获取资产的原始条款；未额外核验购买账户许可。

铁砧沿用已导入的 Quixel Blacksmith Anvil 中等精度模型和材质，用户提供的 [Fab 来源](https://www.fab.com/listings/ffcfdb35-b850-48c8-8863-1c6c9c41fd41)。原始文件在 `SourceAssets/QuixelBlacksmithAnvil/`，导入记录在 `Saved/BlacksmithAnvil/import.json`；交互 BP 不修改扫描材质、纹理与原始碰撞数据。光标来自项目已有 Classic RPG UI，界面来源见 [ServiceUI](ServiceUI.md)。

## 验证入口

- `Scripts/inspect_gideon_merchant.py`：骨骼、动画长度及包内 DialogueWave 原文审计。
- `Scripts/configure_gideon_services.py`：UE 5.8 编辑器创建/保存服务 BP、高亮材质、Controller 光标引用和地图实例；原 UI 与供应商资源只读。
- `Scripts/smoke_gideon_services.py`：实际 L_Prototype 渲染 PIE，真实鼠标投影与 Enhanced Input 注入，检查待机、悬停、走近、对话、交易入口、铁砧入口和关闭生命周期。报告/截图：`Saved/GideonMerchant/`。

本轮 Win64 Development Editor 完整编译成功，真实渲染 PIE **23 项检查通过**（`Saved/GideonMerchant/pie.json`）。覆盖保存的两个对象、放松待机、非伤害目标、真实鼠标投影的高亮/手形、点击后导航到范围内、对话/商店/锻造入口、原始招呼音频组件正在播放及重复播放拒绝、模拟 Escape 关闭、重开与距离退出。已查看商人金色高亮、对话和锻造实际窗口截图，模型处于地面上、UI 显示完整。代码 diff 格式检查和新增资产 LFS 规则通过。

按钮路由通过反射调用已绑定处理器验证，未逐一用物理鼠标点击全部四个选项；Escape 通过 Controller 模拟键事件验证，未另测编辑器默认 Escape 停止 PIE 的优先级。音频验证为原文审计和 AudioComponent 播放状态，未做人工听感验收。未实现或验证实际交易/强化结算、联网交互、打包发行、语音口型。

日志并非零错误：现有 `WBP_MerchantDialogue` 的已删除 `DialogueFooter` 仍留有变量 GUID，加载时触发 UMG 编译器 handled ensure；本轮未改另一进程制作的 UI 资产，实际实例化、显示和交互通过。另有启动 AutomationTest Condition failed 与进口包旧 `Gideon_SkeletonRig` 类缺失警告；未修复旧重定向 Rig，本次直接共用 Skeleton 的待机链通过。

## 对话朝向与铁砧阻挡（2026-11-26）

对话正文页面打开后，NPC 绕竖轴面向玩家，并显示头顶 32×32 的无文字气泡图标。进入交易/强化、关闭或自动退出时隐藏标志并恢复原朝向；无骨骼模型的铁砧不触发此表现。`ConversationYawOffset` 为模型正前方向修正，Gideon 为 -90 度；`ConversationIcon` 引用已有 Classic RPG UI 的 `Chat_eq_icon_nb`，不新增外部资源。图标高度由 `ConversationIndicator` 相对位置控制，默认 220 cm，大小由组件 DrawSize 控制。配置顺序为 C++ 默认 → 服务 BP 默认 → 场景组件覆盖；仅本地交互表现，未增加联网对话会话同步。

铁砧 PropMesh 等比放大到 1.5，并按原网格下边缘调整位置保持落地。`bBlockPropWalking` 在铁砧 BP/场景开启；C++ OnConstruction 以模型局部包围盒更新附属 PropBlocker，随模型缩放。碰撞盒阻挡 Pawn 并参与导航，盒子及模型均禁止 Character StepUp，避免角色把低矮模型当台阶。原 Quixel 模型资产与原始碰撞不改。

局部配置入口 `Scripts/refine_service_presentation.py`；完整初始化脚本同步保留这组默认值。`Scripts/smoke_gideon_services.py` 增加朝向、标志生命周期、1.5 倍缩放、不可跨步设置及真实 Walking 输入穿越阻挡检查。当前验证结果见 Progress 最新记录。

本次验证：完整编辑器构建成功，配置保存成功，实际渲染 PIE 41 项通过（包含动画脚骨朝向和真实行走碰撞）。已检查对话及铁砧阻挡截图。未验证联机、打包、手柄或全部导航绕行方向。详细边界见 Progress 2026-11-26 对应记录。

## NPC 自然转身（2026-11-26）

对话朝向改为按最短角度转身，开始和结束均以五次曲线缓入缓出。Gideon 复用原包 `Turn_Left_90 / Turn_Right_90 / Turn_Left_180 / Turn_Right_180`，按方向和角度选择脚步动作；超过135度选180度动作，低于15度仅轻微调整朝向。转身平均速度 `ConversationTurnSpeed` C++默认140度/秒，Gideon BP覆盖为90度/秒，单次时长限制在0.55–1.4秒；差值小于1度时停止。数值来源为 C++ 默认 → 商人 BP 默认（速度及四个动作引用），场景不可覆盖这些 EditDefaultsOnly 参数。

`UUmbraServiceAnimInstance` 在本地呈现放松待机与转身混合：动作前后各20%平滑混合，待机时间持续推进，转身根骨使用待机根骨以免重复旋转或移动NPC；仅采样姿态，不触发第三方动画通知或提取根运动。Actor控制世界朝向，动画仅负责脚步/身体姿态。关闭对话时平滑转回初始朝向；转身中关闭/重开会更新目标，先完成当前动作再转向最新目标，不强制切断脚步。只有转身期间启用Actor Tick，结束或销毁时清理。

四条动作经编辑器确认同骨骼、非叠加、无通知；原Paragon资产不改。配置入口 `Scripts/configure_service_turns.py`；独立PIE验证 `Scripts/smoke_service_turns.py`，服务回归仍用 `Scripts/smoke_gideon_services.py`。本节替代上文瞬间设置和恢复朝向的实现描述。

当前验证：UE5.8.2完整构建、编辑器配置保存、自然转身35项PIE和服务回归41项PIE通过；已检查动作中间截图。未验证联机、打包、手柄和跨帧率连续视频；证据路径见 Progress 对应记录。
