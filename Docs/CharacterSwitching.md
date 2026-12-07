# 同场景角色切换

## 2026-11-30 改用完整原版（当前）

用户试听后取消短版，CharacterSwitch 改用 `/Game/Asset/DownloadedAudio/SFXMint/SW_TransitionWhoosh87` 完整原版（约1.179秒），不裁剪、不变调，音量仍为0.65。当前清单指向原件；短版资产保留但不再绑定。短版加工脚本仅输出候选清单到Saved，不再覆盖当前选择。验证记录见Progress。

## 2026-11-30 魔法短切换音（已被原版替代）

用户下载并授权接入 SFXMint Sparkle Trail Magic Whoosh 87。原始 WAV 保留于 `SourceArt/Audio/SFXMint/transition-whoosh-87.wav`，通过 UE 5.8 导入 `/Game/Asset/DownloadedAudio/SFXMint/SW_TransitionWhoosh87`。来源页标注 AI 生成、CC0；原件 SHA256、来源 URL 和处理参数见 [当前来源清单](CharacterSwitchAudioSource.json)，原 Kenney 清单保留在 [历史来源](CharacterSwitchAudioSource_Kenney.json)。

`prepare_character_switch_whoosh.py` 从原音频 0.11 秒处截取 0.30 秒，保留主要瞬态，5 ms 淡入、65 ms 淡出，不变调、不归一化。派生 WAV 位于 `SourceArt/Audio/CharacterSwitch/CharacterSwitch_MagicShort.wav`，游戏资产为 `/Game/UI/Party/Audio/SW_CharacterSwitchMagicShort`。`configure_character_switch_feedback.py` 按清单导入并配置中央音频库唯一 CharacterSwitch 行：UI、2D、音量 0.65、固定音高 1.0、冷却 0.08 秒。旧 Kenney 资产保留。Psionic 特效及切换规则不变。

验证入口 `smoke_character_switch_feedback.py`：独立进程读回音效路径、时长、音量、音高和原件存在性，再执行 Q、角色菜单、商店头像及拒绝切换的 PIE 检查。本次结果见 Progress；未进行打包或主观听感验收。

## 2026-11-30 侧栏血条闪动修复与CombatHUD配色

根因：UUmbraPartyEntry 每0.2秒无条件调用模板 SetProgressValue；原模板的该事件在设置Value后无条件把 EdgeGlowIntensity_current 设为 active=5，再由Tick以速度5衰减到idle=0。生命/资源未变化也持续重启高亮，导致闪动。修复只在角色条调用处读取该控件独立DynamicMaterial的Value，目标值未变时不再调用事件；实际数值变化仍触发原反馈，材质重建时按新实例当前值初始化。不修改第三方模板，不取消流动材质，不复制战斗数值计算。

CombatHUD的 WBP_PlayerHealthBar / WBP_PlayerResourceBar 分别改用现有 Mat_GUI_ProgressBar_Green / Blue；配置入口 `configure_player_bar_colors.py`。RestoreHeroHealthBarStyle / RestoreHeroResourceBarStyle 的作者工具同步使用绿/蓝，并修复“已有动态控件就提前返回”导致颜色无法更新的问题。验证入口 `smoke_party_bar_stability.py`，报告及截图位于 Saved/PartyTemplateReview。

本轮验证：完整UmbraEditor Win64 Development编译通过；渲染PIE54项检查通过，其中40帧静态采样的两条边缘高亮均为0，并验证实际扣血/资源消耗更新、变化时仍有原高亮、随后正常衰减、菜单开关、切换两角色后材质重建与数值保留、两角色主HUD绿/蓝配色。已查看 `hud-green-blue-fixed.png`，最终进程正常退出0。未做全分辨率/长时间录像或打包验收。编译时另将既有敌人血条的局部 Slot 重命名为 StatusWidget，解决隐藏UWidget成员导致的C4458，未改其行为；首次资源测试使用了夹具不支持的MaxResource读取，修正测试后通过。

## 2026-11-30 切换表现资产选择

用户已确认特效使用 `/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_Psionic`，并授权在线搜索、下载和接入清晰的UI提示音。选用 Kenney Interface Sounds 的 `Audio/confirmation_001.ogg`（CC0）；仅导入这一条至 `/Game/Asset/DownloadedAudio/KenneyInterfaceSounds/Audio/SW_Confirmation001`。815KB压缩包留在Saved用于筛选，8.8KB原件与许可留在 `SourceArt/Audio/KenneyInterfaceSounds`，作者、URL、SHA256见 [CharacterSwitchAudioSource](CharacterSwitchAudioSource.json)。

`SwitchToCharacter` 在Possess提交、界面重建成功后触发一次 `CharacterSwitch` 音频事件及脚底Niagara。事件追加到枚举尾部以保留原事件值；中央 `DA_Audio_Default` 行为UI分类、2D、音量0.65、固定音高1、概率1、单发冷却0.08秒。最终音量仍乘以库/运行时UI分类音量。Controller蓝图默认值配置 `CharacterSwitchEffect` 与 `CharacterSwitchEffectScale=0.65`；世界位置播放、自动销毁，不附着新Pawn。拒绝、当前角色重复选择和回滚不触发反馈；菜单和商店内切换也共用这一成功入口。配置脚本 `configure_character_switch_feedback.py`，真实PIE验证 `smoke_character_switch_feedback.py`。

本轮验证：完整 UmbraEditor Win64 Development 编译通过；UE命令行导入/保存及独立渲染PIE均正常退出0。PIE19项通过（Q、菜单、商店按钮、同角色/无效/死亡拒绝、单次特效及结束、界面保持），Verbose日志恰有3条 CharacterSwitch 音频调度，均为选定SoundWave且音高1.000；失败路径无额外音效。实际截图已查看，来源哈希和新uasset/OGG的LFS规则确认。证据 `Saved/CharacterSwitchAudio/installed.json`、`feedback-result.json`、`psionic-switch.png` 及 `Saved/Logs/SwitchFeedbackPIE.log`。未做实体按键/主观听感验收、强制Possess失败、多人、Cook或完整购买回归；不将音频调度记录等同于扬声器听感验证。

## 2026-11-30 Q切换与角色菜单保持

切换默认键由F6改为Q，配置来源为 `DefaultGame.ini` 的 `SwitchCharacterKey`，原生默认值同步修改；Controller蓝图默认值仍可覆盖。角色菜单开启时，成功切换后在同一调用内重建菜单以重新绑定所选角色的背包、装备、技能与预览，保持开启和角色/技能主页面，不播放额外关/开菜单音效。切换被拒绝或Possess回滚时不拆除旧菜单；原本关闭的菜单保持关闭。商店静态双头像和交易会话行为不变。下方F6和“菜单关闭”验证记录为历史。

本轮验证：UmbraEditor Win64 Development 完整编译通过；从 L_Prototype 启动的渲染PIE `smoke_character_switch.py -SwitchGreystone` 157项通过。覆盖运行时Q配置、IMC_Default/MouseLook/AttributeDebug无Q冲突、真实Controller InputKey注入Q切换及F6失效、反复切换保持唯一可见菜单/页面/当前角色绑定、各自状态保留、技能树重绑定、普攻和Sparrow三技能伤害、关闭菜单后切换不自动打开、死亡拒绝保留原菜单。报告 `Saved/CharacterSwitchReview/greystone/result.json`；日志 `Saved/Logs/MenuSwitchQ.log`。未做物理键盘/鼠标手动验收、强制Possess失败回滚、多人或Cook；本轮未重跑商店购买套件。进程在通过报告及正常日志关闭后仍返回 `-1073741819`，既有退出阶段异常未定位。

## 2026-11-30 旧版商店布局中的双角色入口（当前实现）

用户澄清“商店使用之前那版”只指外观，不取消点击切换购买角色。保留原商店布局，在原 Greystone 头像位置与右侧增加两个同样竖框的静态头像，分别绑定角色0与1（Rogue）。`WBP_ShopPartyPortrait` 使用原 `PartyPortraitFrame0` 的画刷和原124×180尺寸，不使用HUD的C卡片。选中头像全亮、边框金色，未选中透明度0.68；整个头像框的按钮调用既有 `SwitchToCharacter`，交易忙碌时沿用原切换保护。切换成功后保留同一商人库存，清空未确认报价，重建交易会话并绑定所选角色背包/金币。

`ConfigurePartyUI` 现在同时安装HUD的C模板与商店的旧样式竖框；商店实例名为 `ShopCharacter0/1`，位置在 `ReferenceALayout` 下 (32,18)/(168,18)，尺寸124×180。按用户最新要求，商店 `bUseDynamicPortrait=false`，不创建摄影棚或RT；`PortraitImage` 默认沿用原商店 Greystone 画刷及裁切，角色 PlayerState 的 CharacterPortrait 优先覆盖（Rogue 使用已存在的 T_SparrowFabPortrait），覆盖时清除旧裁切UV。左侧HUD仍为动态头像。下方“恢复上一版”记录为已被纠正的历史误解；不要运行旧 `restore_shop_portrait_layout.py` / `verify_restored_shop.py` 作为当前安装/验收入口。当前购买入口测试为 `smoke_party_trade.py`，动态与生命周期测试为 `smoke_party_ui.py`。

当前静态商店版本验证：完整 UmbraEditor Win64 Development 编译通过；`smoke_party_trade.py` 40项通过（两侧头像按钮实际委托、购买对象/扣款/收货、旧报价清空、库存保持、切回后独立持有、静态图像不同）；`smoke_party_ui.py` 52项通过（HUD动态动画/独立RT、商店静态Texture2D、零活跃捕获、选择高亮、关闭后HUD恢复），后者进程正常退出0。已查看 `shop-click-rogue.png` 的静态双头像和购买结果。购买测试进程报告通过后仍出现退出码 `-1073741819`，尚未定位；启动日志另有引擎 UnifiedErrorTest 相邻的通用 Condition failed 输出，不能声称日志零错误。未执行实体鼠标点击验收、全分辨率、Cook或多人验证。新资产 LFS 规则确认，修改文本 diff --check 通过。

## 2026-11-30 商店恢复上一版（历史误解，已纠正）

按用户后续要求，商店恢复本轮双角色卡片改动前的布局：移除 Shop 的 PartyCharacter0/1，恢复原 PlayerPortrait 与 PartyPortraitFrame0Scale，另外两个旧队员空框仍折叠。左侧 HUD 的 C 模板双动态头像保留。角色切换与商店会话/购买底层逻辑未撤销，商店不再显示 C 模板选择卡片，可继续使用 F6。

`ConfigurePartyUI` / `configure_party_ui.py` 现仅处理 HUD，不再覆盖商店。恢复通过 Unreal 中的 `restore_shop_portrait_layout.py` 保存，不替换二进制文件；`verify_restored_shop.py` 负责原控件树、真实商店显示与保留侧边栏检查。下文商店C卡片截图和54项验证属于恢复前历史，不代表当前商店样式。

本次恢复验证：UmbraEditor Win64 Development 完整编译通过；原商店126个控件名称恢复一致；渲染PIE的10项检查通过（原头像/边框可见、C卡片移除、旧空框折叠、HUD双角色控件保留、商店打开与商品加载），并人工查看 `Saved/PartyTemplateReview/shop-restored.png`。报告为 `shop-restored.json` / `shop-restored-pie.json`。本次未重跑完整双角色购买与动态头像生命周期套件；此前通过结果仅作历史依据。编辑器在报告通过、日志正常关闭后退出码仍为 `-1073741819`，退出阶段异常尚未定位。

## 2026-11-30 多角色 UI 扩展（进行中）

### 已确认的 C 完整模板与动态头像

用户选择 `W_Nameplate_4`（C）并要求继续使用动态头像。`WBP_PartyEntry` 完整复制其 WidgetTree 和嵌套 vendor widgets，外包透明点击按钮与 ScaleBox；不是重新拼装头像框/血条。原包不修改。左侧 CombatHUD 两项固定顺序纵排；商店玩家顶部两项横排，隐藏原静态玩家头像与旧队员空框。选中项金色名称带“当前”字样、透明度1，未选中0.68；点击与 F6 共用切换规则。

- `UUmbraPartyEntry` 读取对应已存在的 PlayerState/GAS/Progression，生命与资源比例送入模板 `SetProgressValue`。未上场状态不存在时显示等级 `—` 和空条，不提前实例化 PlayerState 或发初始物品。
- 动态头像配置顺序：角色 PlayerState 的 `PortraitCaptureClass` / `DynamicPortraitMaterial` 优先，未配置时采用 WBP_PartyEntry 的 Greystone 既有摄影棚 `BP_HerorPortraitCapture` / `M_UI_HeroPortrait`。Sparrow 继续使用自己的 `BP_RoguePortraitStudio`。不修改原摄影棚姿态、镜头、灯光或动画。
- 每个头像创建独立 transient 摄影棚、RT 和 MID，沿用 `UUmbraCharacterPreviewComponent`，20 Hz。新增 Settings `bAllowWithoutSource` 默认false，仅本角色栏为true，允许未上场角色使用摄影棚自带模型和Idle动画；既有菜单/头像预览默认生命周期不变。头像展示不运行战斗Pawn、不碰撞、不复制。
- 控件0.2秒刷新选择状态和真实属性；祖先控件隐藏时暂停捕获及灯光，恢复可见时继续，NativeDestruct释放摄影棚。具体卡片尺寸/位置在 HUD 与 Shop Designer；Index与名称为实例字段，模板与回退摄影棚在 WBP_PartyEntry Class Defaults。
- 安装入口 `Scripts/configure_party_ui.py` / `ConfigurePartyUI`：首次创建完整副本，重复运行保留已存在卡片布局与模板手改；显式保持原静态商店玩家头像隐藏。安装前副本 `Saved/PartyTemplateReview/BeforeAssets`。视觉/生命周期脚本 `Scripts/smoke_party_ui.py`。

当前本阶段完整编译与UI资产保存已完成。最终 `smoke_party_ui.py` 渲染PIE的54项检查通过：独立动态RT、两人Idle持续动画、未上场不创建PlayerState、真实按钮回调切换、选中状态、商店内切换、隐藏HUD捕获暂停、关闭商店销毁其摄影棚并恢复HUD。已查看左右角色栏和商店实际截图，修复了Greystone离场景摄影棚被高度雾染蓝及恢复显示时的模板示例闪现。测试证据 `Saved/PartyTemplateReview/ui-result.json` 与 `party-*.png`；日志 `Saved/Logs/PartyUIFinal.log`。

`Umbra.Trade.AtomicBarter` 自动化1项通过，失败0/警告0，报告 `Saved/PartyTemplateReview/Automation/index.json`。部分渲染编辑器进程在写出通过结果且日志正常关闭后，进程退出码为 `-1073741819`，不能将其描述为整个进程零错误退出；独立进程重新加载和功能验证通过，退出阶段问题未定位。切换音效与特效仍未获用户资产选择，不擅自接入。

- 已增加 `SwitchToCharacter(CharacterIndex)` 和 `GetActiveCharacterIndex()`；F6 仍通过同一切换入口循环。无效索引及选择当前角色不触发切换。
- `GetCharacterPortrait` 保留只读静态图访问，不为显示头像提前生成角色或发放初始物品；本次双角色栏使用上方用户确认的动态摄影棚方案，不依赖静态图。
- 商店切换期间拒绝待处理交易；成功接管后重建同一商人的交易界面，重新绑定新角色背包/金币/装备比较，生成新 SessionId，并丢弃双方未提交报价。商人 Actor 和库存不重建。常规死亡/重生的 SetPawn 服务清理保持；主动角色切换由切换流程负责服务生命周期。
- 完整模板预览脚本 `Scripts/review_party_templates.py`，结果 `Saved/PartyTemplateReview/CompleteTemplates/`；选定C后仅保存项目UI副本，不保存第三方源资产。
- 左侧双角色 UI、商店双动态头像及选中样式已接入。切换音效/特效待用户选择：`Scripts/review_character_switch_fx.py` 生成 Psionic / DarkMagic / Wind 的实际PIE候选（仅预览，scale0.65）；原有反向Whoosh与DeepHeavy原录音作为试听，不导入或改写音频库。
- 本阶段验证：匹配 UE 5.8 的 UmbraEditor Win64 Development 编译通过。专用渲染 PIE 脚本 `Scripts/smoke_party_trade.py` 的 26 项检查通过（`Saved/PartyTemplateReview/trade-result.json`）：显式选择、商店会话更新、两人分别扣款收货、切回保留购买物品、未选中角色库存不变、旧屏幕不能操作报价、商人不补货。首轮暴露的 SetPawn 提前关闭服务问题已修复后重跑通过。最终运行阶段未发现新增 Python/运行时错误；启动仍有既有 Automation Condition failed 与第三方输入告警。
- 尚未验证：物理鼠标/键盘手动操作（本轮注入真实按钮OnClicked回调）、切换音效/特效正式接入、失败 Possess/碰撞回滚、交易请求挂起状态、所有地图/分辨率、网络和打包；本轮未重跑全套 Umbra 自动化或历史 F6 战斗回归。

2026-11-30。单人 PIE / Standalone 中按 **Q**，在 Greystone 和 Sparrow 之间循环切换。沿用地图原本的初始角色；世界不重载，敌人、掉落与地下城流程仍在原世界中运行。

## 状态与边界

- 两名角色分别保留本次游玩的 PlayerState：背包实例、装备实例、金币、等级/经验、技能等级、属性与药水数量。第一次切到另一角色才按其 Blueprint 初始化；后续切回不重发初始物品、不重置生命。
- Controller 保持不变；退出角色的 Pawn 销毁，新 Pawn 在当前世界位置生成并 Possess。出生位置允许引擎做碰撞调整；没有可用位置或资产加载失败则保留原角色。GameState 玩家列表只保留当前角色。
- 冷却和限时效果按世界时间继续计时；离场角色没有 Avatar，不运行被动生命/资源恢复。角色附着的瞄准、持续技能表现和调试临时效果走现有生命周期清理；守护护盾及其临时加成结束。战意 GE 可继续计时，但当前 Avatar 迁移钩子不重建它的附着表现；本版不承诺所有持续状态/VFX 无损往返。
- 死亡、眩晕、冻结、离地及能力尚在执行时拒绝切换。已经打开的角色菜单保持开启和当前主页面，普通服务界面关闭；HUD、技能栏和菜单在新角色上下文中重建。交易界面按上方扩展规则恢复同一商人并清空未提交报价。
- 仅支持单人本地世界，网络模式明确拒绝。退出 PIE、重载世界或重开局不保留角色状态；没有增加存档系统。

## 配置与实现

`DefaultGame.ini [/Script/Umbra.UmbraPlayerController]` 的 `PlayableCharacters` 配 Pawn / PlayerState 软类引用，`SwitchCharacterKey` 默认 Q；对应 Controller Blueprint Class Defaults 可覆盖配置。原生规则位于 `UmbraPlayerControllerCharacters.cpp`，Blueprint 可以调用 `SwitchToNextCharacter`，布尔返回值表示是否成功。

当前两组资源为 `/Game/Blueprints/Player/BP_UmbraPlayerCharacter` + `BP_UmbraPlayerState`，以及 `/Game/Characters/Rogue/BP_Sparrow` + `BP_SparrowPlayerState`。不修改角色或地图二进制资产。

## 验证

脚本 `Scripts/smoke_character_switch.py` 在匹配版本 UE 中启动 PIE，创建临时测试状态、不保存资产。默认从 Sparrow 地图开始，`-SwitchGreystone` 从默认 Greystone 地图开始；`-SwitchNoCapture` 配合 `-NullRHI` 跳过截图。结果分别写入 `Saved/CharacterSwitchReview/{sparrow,greystone,logic}/result.json`。

2026-11-30 当前验证：

- UE 5.8.2 `UmbraEditor Win64 Development` 构建通过。最后成功构建使用 `-MaxParallelActions=2`；有既有引擎 API 弃用/工具链警告。
- 两个起始地图的渲染 PIE 各114项检查通过：实际 Controller `InputKey` 接收 F6、反复切换、原 PlayerState/物品 GUID/装备/等级/经验/药水/生命保留、位置与敌人不重置、世界只剩一个可玩 Pawn、菜单关闭与技能树重绑定、切回后的普攻伤害、攻击中和死亡拒绝。已查看角色截图及 Sparrow 菜单截图。
- NullRHI 补充 PIE 119项检查通过，包含切换后 Sparrow 三项技能各自激活并结算伤害。结果 `logic/result.json`，日志 `Saved/Logs/CharacterSwitchLogicPIE.log`。额外一次渲染启动因当时并发编辑器导致显存耗尽，在进入 PIE 前退出；未计入通过结果。
- `Umbra.Rogue+Umbra.Damage+Umbra.Skills+Umbra.Audio.Damage` 共22项自动化通过，失败0、带警告成功0。报告 `Saved/CharacterSwitchReview/Automation/index.json`，日志 `Saved/Logs/CharacterSwitchAutomation.log`。
- 检查了 Output Log：测试执行阶段无新增脚本/运行时错误；启动阶段仍有历史日志已有的 `LogAutomationTest: Condition failed` 以及第三方旧输入轴/资源告警，不将它们描述为已修复。

未验证：物理键盘/鼠标手动操作、所有地图/地下城完整流程、持续效果全部组合、碰撞失败和缺失资产的实测回滚、打包、多人及音频听感。手动验收：进入原 Greystone 地图，点击游戏视口，按 Q 切到 Sparrow，测试移动与 1–3 技能；再按 Q 切回，确认 Greystone 技能与装备界面正常。
