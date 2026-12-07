# Sparrow 游侠首版接入

> 2026-11-30 技能设计修订：快速射击目标改为新版7箭及每箭最多2次弹射；穿透基础与分裂/分身/重弩变体分开。完整规则见 [RogueRangedSkillsDesign](RogueRangedSkillsDesign.md)。本文记录既有实现，不表示新方案已实装。

> 2026-11-30 展示更新：玩家已改用 Rogue Sparrow 兜帽皮肤，独立头像/全身预览改由 Greystone 展示蓝图派生副本承担。当前资产、制作入口与验证见 [RoguePreviewRepair](RoguePreviewRepair.md)。下文早期静态头像与简化展示配置不代表当前制作流程；移动和技能仍按本文已实现边界。

2026-11-29。用户在动画审查后指定连射、穿透射击、箭雨，排除独立灌注，并授权开始角色制作。本文件记录当前实现；早期候选方案中的烟幕、陷阱、专精、额外位移不属于实施范围。

## 试玩入口

打开 `/Game/Characters/Rogue/Maps/L_SparrowPrototype` 并 PIE。独立 GameMode 使用 BP_Sparrow、BP_SparrowPlayerState，保留共享控制器、HUD、背包、装备、商店/锻造、经验与学派规则。原 Greystone 地图和默认启动角色不切换。

- 普攻沿用目标选择与连续攻击输入，射程 1100 cm；超距/遮挡走现有追敌入口。真实箭矢扫掠 Pawn/WorldStatic/WorldDynamic，命中后才结算伤害和回能。
- `1` 连射，`2` 穿透射击，`3` 箭雨；4–6 留空。`R` 药水、空格闪避沿用共享能力。
- 背包增加“游侠练习弓”，通过既有装备操作穿戴；保留学派验证装备。角色持弓模型来自 Sparrow 本体，暂不随装备替换外观。

## 动画与参数来源

| 功能 | 已接入动作 | 当前节奏（秒） |
| --- | --- | --- |
| 普攻 | Primary_Fire_Med | 基础周期 1，释放 .3；继承现有攻速归一化规则 |
| 连射 | Primary_Fire_Fast 连续三段，速率 1.2 | 首箭 .20/1.2，后续间隔 .5，总动作 1.5；每箭更新本地鼠标方向 |
| 穿透 | RMB_Drawback 前 1.8 秒以 3 倍播放，接 RMB_Fire 以 2.4 倍播放 | 起手 .6，释放 .68；点按，无长按蓄力 |
| 箭雨 | Q_Ability | .45 发射，之后 .5 落箭；按下时锁定地面，单轮、每目标一次；18支纯表现箭与倒计时同步下落，范围圈半径等于伤害半径 |
| 移动/死亡 | idle、Jog_Fwd、Death_Fwd | 共用移动与死亡规则 |
| 闪避 | Manny MM_Dash 经项目内 IK Retargeter 转为 Sparrow 动作 | 共用闪避距离、冷却、取消、墙体检测 |

稳定规则在 C++，引用和参数在 `/Game/Skills/Rogue/DA_*`、GA_SparrowBasicAttack、BP_Sparrow、BP_SparrowPlayerState。修改资产可覆盖 C++ 默认值；重新运行显式 authoring 脚本会把相应字段恢复为脚本值，不应在手调后无意重跑。

当前技能冷却分别 4/6/10 秒、范围 1400 cm，箭速 2400 cm/s，箭碰撞半径 6 cm，箭雨半径 320 cm。零费用沿用当前 Greystone 动画迭代配置；每箭费用与首次发射提交冷却的逻辑已支持非零费用，但最终费用、伤害倍率和冷却平衡未定稿。三技能暂复用同一等级伤害基础，各次命中独立读取现有技能等级/学派配置，不是最终平衡方案。

项目现有 `Config/DefaultEngine.ini` 设置 `umbra.Skills.IgnoreCooldowns=1`，优先于上述职业技能冷却配置，试玩与 UI 当前显示零冷却。需要测试实际冷却时在控制台设为 0；本次未改变全局调试偏好。药水/闪避仍走其共享独立规则。

移动请求在当前拉弓释放后中止后续动作/箭矢；闪避或硬中断立即取消未发射部分。已发射的箭与箭雨有独立生命周期。穿透箭每个敌人最多命中一次，实体障碍终止箭矢。

## 共享系统与结算边界

复用 PlayerState/GAS/装备/派生属性/经验/金币/物品转移及服务交互，不建立第二套计算。技能树节点按实际角色槽绑定，隐藏未配置槽，替换技能名称和图标。技能伤害仍通过现有等级、学派与强化链，连射说明明确标注单箭伤害。

PlayerState.CharacterPortrait 提供可选职业头像；HeroInfo、HUD Portrait 和服务界面投影同一引用，未配置角色保留旧美术。Sparrow 头像由实际模型离屏场景捕获，三枚技能图标由 `Scripts/create_sparrow_icons.py` 生成项目自有单色符号，源 PNG 位于 `SourceArt/Rogue`，经 UE 导入 `/Game/Characters/Rogue/UI`。没有使用 AI 生成人物或第三方下载。

每次箭矢发射时冻结攻击力、法强、暴击、幸运、等级、来源标签和伤害加成条目；飞行期间换装/来源状态消失不改变这支箭的进攻数值。目标防御和状态在命中时读取。连射各箭分别在发射时冻结；技能等级/学派配置在激活时捕获。沿用护盾、零伤害、闪避、格挡和权威伤害反馈入口。

DamageAudio Form 追加 Arrow（保留旧枚举值），按真实箭矢交付覆盖普攻装备推导，沿用实际受击表面、火焰附层、零伤害/护盾门槛及音族节流。中央 DA_Audio_Default 追加 Flesh/Metal/Wood 三类原包弓箭命中声音和 Sparrow 受伤/死亡语音，不复制伤害音频规则。来源为既有 BattleSoundLibrary 和 ParagonSparrow，未下载新资源、未移动第三方包。发射声属于技能表现，命中声仅由已结算伤害触发。

## 验证记录与限制

- UE 5.8.2，UmbraEditor Win64 Development 全量及末次增量构建成功。
- 末次22项 `Umbra.Rogue`、`Umbra.Damage`、`Umbra.Skills`、`Umbra.Audio.Damage` 自动化全部通过，失败0、带警告成功0，包括飞行进攻快照/实时目标护甲、既有 Greystone 回归及中央音效库/伤害音频路由。报告 `Saved/RogueReview/Automation/index.json`，日志 `Saved/Logs/SparrowAutomation.log`。
- 最终渲染 PIE 9 场景通过：普攻、三箭连射、穿透、箭雨、箭雨发射前/后中断、连射移动中断、穿透遇墙、双目标穿透。后者两个目标分别44伤害；三箭132、移动中断两箭88，箭雨发射前取消0、发射后取消44。测试使用固定属性 fixture，并非平衡数值。结果 `Saved/RogueReview/sparrow-pie.json`，日志 `Saved/Logs/SparrowFinalPIE.log`。
- Sparrow 地图内共享生存流程 49 个检查通过：药水消耗/回血/满血拒绝/拾取/充能/死亡限制，闪避 500 cm、冷却、挡墙、取消、特效清理及饰品顺序。结果 `Saved/RogueReview/Survival/result.json`；查看了药水与闪避场景截图。
- 角色装备/界面58个检查通过：真实背包练习弓穿戴、派生攻击力、经验升级、角色菜单开关、HUD/角色面板头像以及42个运行时技能树节点按角色槽绑定。已查看 `Saved/RogueReview/skill-tree.png`、`character-menu.png` 和 `rain-gameplay.png`；修复了旧头像图集裁剪 UV，图标为三种射击符号。
- 离屏脚本使用 `-nosound`，音频只验证引用/路由，未完成听感验收。商店、锻造、金币及完整掉落链沿用共享实现，未对 Sparrow 逐条重跑全部历史业务场景；六学派与三个新技能的所有组合尚未穷举。
- 尚未验证远程客户端每箭重新瞄准、多人延迟/复制、打包运行；当前逐箭重瞄准只在本地权威控制器采样。未宣称联机完成。
- 尚需用户试玩验收动作衔接、节奏、音量、箭雨视觉覆盖与平衡。移动 AnimBP 当前是 idle/Jog 的简单混合，未扩展方向瞄准、急停转身或装备换模。原包 Orion_Proto_Retarget 的旧 Rig 类加载警告存在，未改写第三方资源。

## 重建与回归

在匹配 UE 中运行 `Scripts/build_sparrow_assets.py`：创建/配置角色与三个技能 → 重定向闪避 → 接入声音与练习弓。仅脚本化编辑 UE 资产，不直接改写二进制。运行前确认备份/现有手调字段，因为这是显式 authoring，不是运行时启动脚本。

最后由 `capture_sparrow_portrait.py` 离屏捕获头像并调用 `finalize_sparrow_ui.py` 接入 HUD 与三个图标。构建脚本此阶段需要渲染 RHI，不能使用 NullRHI；图标 PNG 已包含在 SourceArt，可用上述 Pillow 脚本重新生成。

`Scripts/smoke_sparrow_character.py`、`Scripts/smoke_sparrow_parity.py` 和 `Scripts/smoke_survival_skills.py -SparrowSmoke` 均使用临时 PIE fixture、不保存测试状态。自动化命令：`Automation RunTests Umbra.Rogue+Umbra.Damage+Umbra.Skills+Umbra.Audio.Damage`。不使用 computer-use。
