# 敌人坚韧吸收层（2026-11-27）

2026-11-30 分类设计规定：普通无额外血条，精英有额外血条并增大体型，四类定义与待确认数值见 [敌人分类评审](EnemyClassificationReview.md)。本文件下述默认容量描述现有实现，尚未按新分类批量迁移。

用户确认将物理韧性与魔法耐受合并为一至多段额外生命。先消耗坚韧，耗尽才允许物理控制和元素异常；场景敌人采用动态材质覆盖血条。不是玩家强固或面板坚韧指标，也不再是按命中次数扣除的双条。

## 规则与配置

- `UUmbraEnemyDefenseComponent.ToughnessLayers`：0–16层，默认1；`ToughnessLifePerLayer`：每层占重置时最大生命的倍数，默认1，合法范围0.01–100。总容量=最大生命×每层倍数×层数。普通敌人由BP组件默认值覆盖C++默认；ARPG敌人由`UUmbraEnemyDefinition`同名字段最终覆盖组件值，并在正式出生属性应用后重置。
- GAS复制`Toughness`、`MaxToughness`、`ToughnessLayerSize`，单位为伤害点。所有物理/魔法通道结算防御、抗性、格挡后合并一次；已有技能`Shield`先吸收，余量扣坚韧，最后溢出扣生命。不增加额外减伤或破层增伤。
- 吸收适用于直接、周期、反伤；零伤害/闪避不扣。旧`DefenseHit.Type`、`MinimumInterval`、`bConsumesPoise`不再允许攻击绕过吸收池。旧字段仅为资产反序列化兼容保留，不作为新的容量来源。
- 坚韧剩余>0时，受击控制（含直接拉拽/击退/击倒/浮空入口）、冻结/燃烧/中毒准入和新的周期附魔附着均被阻止。全部坚韧耗尽的同一次有效直接命中可以触发对应控制/异常，包括恰好打空且没有生命溢出的命中；反伤/独立周期伤害仍不触发新控制和异常。
- 一次大伤害可以贯穿多层并造成死亡，不丢弃跨层溢出。破一层但尚有其他层时仍受保护。
- 无自动战斗恢复；出生、明确的敌人重置/脱战返回重置恢复全部容量。容量以该次重置时最大生命快照计算，普通治疗不恢复坚韧，中途最大生命变化不赠送新层。重置清除已有元素异常，死亡仍沿用原清理。
- 飘字包含坚韧实际吸收量与生命溢出；玩家技能护盾原飘字口径保留。音频、普攻生命伤害测量与幸运/反伤原判定未扩展为坚韧命中触发。

## 视觉与授权范围

- `Scripts/configure_enemy_toughness.py`仅保存`/Game/UI/Enemy/WBP_EnemyHealthBar_01`与项目自有`M_EnemyToughnessOverlay`、`M_EnemyVitalsFrame`；脚本比较全部`Content/UI`资产哈希，其他UI发生变化则失败。
- 场景条144×18，内层红生命与覆盖材质共用132×10区域；空心金属框左右6、上下4单位，尖角端帽、上亮下暗细轨，没有额外黑底。旧黄/紫独立条移除。底层生命继续使用已有控件/连线，覆盖层使用独立MID，不改第三方模板材质。尺寸及材质由配置脚本最终覆盖基础C++布局助手的初始样式。
- 视觉参考[Diablo IV敌人Barrier实机图](https://static.icy-veins.com/wp/wp-content/uploads/2023/07/Barrier1.jpg)与[识别说明](https://www.icy-veins.com/d4/guides/barrier-status-effect/)：重点为蓝白发亮薄膜边缘、能看见内部红血的半透明覆盖。当前材质中心不透明度约0.40、边缘约0.97；保留已确认的按剩余比例从右向左揭露生命表现，不声称像素级复刻原版动画。简单金属端帽为项目自有设计。
- 材质`Fill`表示当前最外层剩余比例，`Layers`表示剩余总层数；顶部亮刻痕表示额外完整层（N层显示N−1刻痕）。整数层边界显示满层而非0；没有坚韧时覆盖材质完全透明。跨层时当前层重新显满、刻痕减少，底层真实生命独立更新。
- 英雄CombatHUD生命/资源条、经验条、上方详细目标UI和其他UI资产不在本轮保存范围。旧静态三条配置脚本是历史入口，不应用于新布局。
- 材质由UE编辑器节点创建，薄膜/边缘/刻痕与空心金属边框为项目自有程序化表现，没有导入游戏截图或外部素材。

## 验证

### 2026-11-27 边框与薄膜视觉迭代

- 本轮仅修改场景UI资产及配置/验收脚本，没有C++或战斗规则变更，未重跑C++构建及原五项自动化。UE5.8.2材质/WBP保存最终0错误、2条既有Python字段警告，日志`Saved/ToughnessPolish/ConfigureAccepted.log`。
- 原圆角画刷保留的DrawAs与透明Tint会覆盖/隐藏材质效果：最终显式设置Image和不透明白Tint，并纳入运行时断言。一次保存因其他技能测试编辑器占用失败，等待其退出后重试成功；早期失败日志保留，不计入最终通过。
- 最终带渲染PIE通过62项检查：出生容量、英雄原动态材质、场景边框资源/绘制模式/可见Tint/尺寸、满/半/空/两层、跨层溢出、无自动恢复。证据`pie.json`和`PIEAccepted.log`；查看了最终`full.png`、`half_detail_3x.png`、`broken.png`。`half.png`为正常尺寸，`half_detail_3x.png`是仅在PIE临时放大控件3倍的细节图，截图后已恢复1倍，未保存放大尺寸。
- 从本轮开始的全部Content/UI SHA-256对比仅三个授权资产变化，见`task_baseline.json`、`final_scope.json`；Python语法、LFS规则、受影响已跟踪文档空白检查通过。最终PIE无Python/Blueprint/材质编译错误，仍有既有启动Condition failed。未验证多人、Cook/打包、各分辨率DPI及完整Umbra.*，没有提交或推送。

### 前轮坚韧规则实现验证（历史记录）

- UE5.8.2 `UmbraEditor Win64 Development`完整构建成功（Saved/ToughnessOverlay/BuildFinal.log）；测试请求来源修正后的增量构建成功（BuildTestFix.log）。初轮声明错误已修正，不把失败构建计为通过。
- 自动化：`Umbra.Combat.EnemyDefenses`、`EnemyPoise`、`ElementalStatuses`、`Umbra.Damage.CombinedDefense`、`Umbra.Attributes.SecondaryGameplay`通过，仅代表这些专项。初轮EnemyDefenses把周期伤害错误标为普通攻击，改为Skill来源后单独重跑通过。证据Automation/index.json与AutomationFinal/index.json及对应日志，均位于Saved/ToughnessOverlay。
- 编辑器材质/WBP配置0错误、2条既有Python字段警告。保存与最终全UI SHA-256比较仅世界敌人WBP和新覆盖材质变化；玩家HUD/详细目标卡资产未变。证据configure.json、final_scope.json、ConfigureFinal.log。
- 带渲染PIE通过58项检查：7个实际敌人出生容量、旧双条移除、零间距、原英雄生命/资源材质保持、真实命中驱动的满/半/空/两层及跨层溢出、材质Fill/Layers与GAS一致、无自动恢复。已查看引擎导出的half.png与broken.png，确认覆盖消耗后露出红条且空层透明；其他状态截图full.png、two_layers.png。证据pie.json、PIE.log。
- 两个新脚本语法与资产LFS检查通过；PIE日志没有Python、Blueprint或材质编译错误，但保留既有启动`Condition failed`记录。未验证多人复制/延迟、Cook/打包、全技能组合、战斗难度平衡或真实AI回家路径；本轮未跑完整Umbra.*。

历史双条规则见[EnemyDefenses](EnemyDefenses.md)，本文件取代其战斗计数与恢复部分。
