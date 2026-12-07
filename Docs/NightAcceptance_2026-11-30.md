# 夜间验收记录：2026-11-30

## 早晨从这里开始

- Greystone：`/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo`。
- Rogue：`/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue`。
- 用关联的UE5.8.2打开地图，默认PlayerStart启动PIE。按C打开背包，双击穿戴初始装备，再C关闭；左键移动/攻击，1–6或Rogue的1–3技能，R药水，Space冲刺，250cm内F交互，死亡/完成后Backspace重开。地图不自动替用户装备，原项目默认地图与角色不变。
- 推荐路线：入口神龛 → 墓道 → 中庭 → 蓝色可选圣物室/箱子 → 东侧回礼拜堂两波 → 前厅补给 → 最终精英/石箱 → 东端F出口。最终精英是临时终点，不是新Boss。配置见[NightDungeonDemo](NightDungeonDemo.md)。
- **时长目标未达成**：目标15–25分钟；Greystone包含支路、正常战斗完整通关实测318.152秒（5分18秒）。Rogue结果见下表。这是较短的可玩原型，不能以设计目标充当实测时间。

5–10分钟快速检查：先在Greystone穿戴背包的MainHandFire、OffHandFire、HeadFire、ChestFire、HandsFire、LegsFire，F使用神龛并重复按F，观察一次性状态与60秒倒计时；打墓道两敌，检查点击地面、低墙转角、真实技能冷却和药水。再打开Rogue地图，穿戴Rogue.StarterBow及四件防具，查看兜帽、固定头像、三箭动作、飞行及命中。时间足够再清主路，打开最终箱并F退出；快速检查不替代完整通关。空装备冲入会明显更难。

## 最终执行结果

证据根目录：`Saved/NightRun_2026-11-30/A_Dungeon/`。所有本轮UE运行均为带渲染的离屏PIE（自动化另用NullRHI），均使用nosound，**没有实际试听**。脚本控制真实导航与既有能力/输入，不修改生命/伤害/冷却、不无敌、不直接调用完成函数；这不是人工游玩时长。

|项目|结果|证据|
|---|---|---|
|最终完整构建|通过|Build10.log，UmbraEditor Win64 Development，编辑器关闭后构建|
|Greystone完整通关|通过|Greystone07.complete.json；318.152游戏秒|
|Rogue完整通关与奖励|通过|rogue/acceptance.json；完成标记=True；248.826游戏秒|
|真实冻结/毒火与清理|通过|Elements09.final.json、ElementsGameplay/visual_review.json；已查看连续帧|
|失败重开、神龛与点击|通过|restart.json；使用真实敌人伤害和Backspace|
|Rogue箭尖与连续动作|通过|RogueVisual/acceptance.json及连续帧；目视意见另记|
|Rogue箭雨方向|通过|RogueRainVisual/acceptance.json：149帧、720箭体采样方向向下；目视偏细，辨识度仍待改善|

- Greystone完整路线使用实际初始库存正常穿戴上述六件装备；曾在仅装备主手时真实死亡，保留Greystone06.death.json。成功记录Greystone07.complete.json、greystone/acceptance.json包含逐秒位置/生命/护甲、遭遇与交互序列，combat连续帧和路线节点图。它发生于箱盖/补光最后细化前，玩法及奖励生成链相同，不能把后加的满包测试算进这次结果。
- Rogue完整流程的满包检查只在战斗结束后添加临时库存填充件：确认InventoryFull不改变地面奖励GUID/词缀，移走一件再拾取同一实例，清理全部填充件。这是独立容量夹具，不把夹具当战斗奖励。地图正常运行不自动填包。
- 没有实体封门；主路按顺序触发，出口检查全部必需遭遇。两角色完整路径证明所走通道/转角可达，没有穷尽所有边界、跳跃落点和镜头遮挡组合。
- 自动化报告Automation/index.json：29项中24 Success、3 SuccessWithWarnings、2 Fail，即27项通过。PoisonFireReaction、PoisonFireLifecycle、ElementalStatuses、PlayerDeath、技能冷却/快照及伤害音频路由相关项通过。
- 失败Umbra.Combat.Maintenance：逻辑攻击/测量期待一次生命伤害，实际为0；测试未清当前耐受，疑似旧夹具假设不匹配，但未在本轮修改前执行同项，不能宣称已证实是基线问题。失败Umbra.Loot.Armor1730Definitions：旧断言期望无词缀/主属性需求0，当前资产出现需求10。保留失败，没有删除断言或为全绿修改正式数据。

## 动作、元素及声音

Rogue轴审计最初发现三个DA的箭长轴与飞行轴不平行。通过UE导出原网格并查看几何投影，确认箭尖在局部-Z；三个技能DA改Pitch90、scale .55，约87.1cm长。随后只读审计shaft_axis_parallel_flight全部为true。几何/配置证据arrow_geometry.png、ArrowAxis/configuration.json；RogueVisual03录得29.976秒557帧，768个直射箭变换采样的尖端/飞行方向点积均为1；查看了三次离弦、实际目标受击及穿射序列。该次未采到箭雨，不能将通用断言文案当成箭雨实测，后续独立RogueRain01正常释放录得149帧、720箭体采样，箭尖与向下方向点积均为1。已查看落箭时段及后续动作原帧，但箭体在石地背景偏细、辨识度不足，列为视觉遗留问题，不宣称还原验收通过；见RogueRainVisual/visual_review.json。没有修改供应商网格、人工Studio摄像机/灯光或固定`/Game/Characters/Rogue/UI/T_SparrowFabPortrait`。

真实元素驱动开启技能1剑气模式后使用初始Cold主手，待活敌自然解冻，再用Poison主手剑气及OffHandFire环绕剑。不能用普通物理攻击代替学派伤害；同一剑气4秒冷却的换装连招可能错过中毒窗口，因此使用独立冷却的火技能。先前直接火击致死不爆炸、普通攻击不冻、过早输入被攻击恢复期拒绝等失败均保留；没有缩短冷却来制造通过。

新霜壳/爆发五份材质已接入项目要求的Substrate Front Material，霜壳增加SkeletalMesh/Clothing/MorphTargets使用标记；MI_NightFrozen系列负责实际俯视镜头中的亮度。原敌人材质和Overlay不写入。配置/强制重建入口见[FrozenPresentation](FrozenPresentation.md)。已查看Elements09的连续帧，确认完整霜壳、绿→橙扩散和淡出；具体帧号在ElementsGameplay/visual_review.json。播放时以acceptance.json的frames数组为准，目录中未被该数组列出的早期失败余帧不算最终证据。人工听感、多人、Cook、极低帧率、全部薄墙/高低差/取消时机矩阵及所有模型布料均未穷尽验证。

## B/C批次整合

|批次|整合结果与证据|
|---|---|
|B01 flight_safety|基线SHA匹配后应用弓口/飞行对象过滤与寿命末段扫掠；构建通过，REVIEW在批次内|
|B02 release_alignment|编辑器工具、Primary/RapidFire蒙太奇、离弦时间/间隔/并发配置已执行；RuntimeEvidence/release_alignment/configuration.json|
|B03 release_presentation|实际发射接受后才播离弦表现/声音，失败走中断；应用并构建|
|B04 audit_and_docs|正式[RogueCombatPolish](RogueCombatPolish.md)与只读审计完成；原审计和修正后审计都保留|
|C01 Reaction|统一GAS毒火Reaction、消费毒与周期Poison载荷；两项新增反应自动化通过|
|C02 Presentation|新表现Actor/材质/BP及三种敌人父BP绑定完成；A追加Substrate、布料使用标记与俯视亮度修正，实际结果见上表|
|C03 EdgeCoverage|重入、周期毒取消/火保留、精确边缘测试与文档修订应用；PoisonFireLifecycle通过|

冻结批次原文件未改；每批REVIEW记录审查与最终边界。B/C只交付文件，UE保存、构建及PIE由A串行执行。没有commit/push/reset/clean，没有替换整个共享文件来消解冲突。新二进制只由UE保存，Git LFS属性另行核验。

## 失败记录与日志边界

Build01–03记录API/UHT和unity名称歧义问题；限定UmbraUIExpansion::Save/Place调用后Build04起通过，后续整合重新完整构建。Build09修正Backspace重开；最终构建见结果表。编译有引擎弃用、工具链版本及现有数值警告，不是零警告。

Greystone01–05为FKey、Python API、旧库存假设、把正常跳跃误判落图等驱动失败；06实际死亡，07通关。Rogue01误用包含内存地址的对象字符串比较身份；改GUID/词缀export_text。Rogue02清完遭遇后驱动每帧StopMovement导致拾取接近停住，保存live与日志；请求关闭无窗口句柄返回false后，仅停止已核实PID/命令行的自有离屏测试，所有作者资产此前已保存。它不计完整通关。Elements01普通物理入口错误、02致死火击、03同技能冷却错过毒窗口、04/05错误断言UE材质setter返回值、06恢复期输入未接受、07清理检查访问已经销毁的敌人组件；08真实逻辑通过，09含最终亮度和连续画面复验通过。RogueVisual01的远处投影点不在当前可见地面内，停止该自有测试后改成近处真实点击再导航，未改游戏点击规则。RogueVisual02还修正了Python网格getter未暴露的问题，改用static_mesh属性。相应日志保留。UE5.8本地SetMaterialInstanceVectorParameterValue写入后固定返回false，最终脚本改成读回参数验证。

仍可见供应商ORM虚拟纹理兼容警告、旧Rig类加载警告、死亡时ArmorPart布料骨骼警告，以及自动化瞬态世界Greystone动画除零警告。启动期UnifiedError测试消息与本轮Umbra测试失败分开记录，不能把整份日志说成无错误。实际新增材质问题已单独修复与复验。

## 设计交付（只有方案）

[Boss设计](DungeonBossPlan.md)、[Greystone技能分支](GreystoneSkillBranchesPlan.md)、[传奇威能](LegendaryPowersPlan.md)、[技能分支UI](SkillBranchesUIPlan.md)。没有实现新Boss、完整技能分支、传奇/存档系统。

## 回退及未覆盖范围

最快返回原`/Game/Dungeons/AshenMonastery/Maps/L_AshenMonastery_Greybox`或原角色地图；项目默认入口未改。演示采用开发屏幕提示和单人本地权威交互，不宣称远程客户端或Shipping可用。地图尚短、建筑仍是低墙模块化原型，未达最终美术质量；石箱是开盖姿态切换，不是连续动画。

共享代码按B/C baseline、patch、REVIEW逐hunk审查恢复，先检查后续修改；A新类在Source/Umbra/Dungeon，EditorTools限定名修复原本在A_Dungeon/UmbraUIExpansion.before.cpp。反射/构造回退需关闭编辑器完整构建。地图及资产删除/恢复必须通过匹配UE和引用检查，不能文件系统覆盖uasset或整树reset。Rogue资产备份在B_Rogue/RuntimeEvidence/release_alignment/backup及A_Dungeon/ArrowAxis；元素前版本在C_Elements/IntegrationEvidence/Before_*。还原后重新跑相关PIE，历史通过不自动适用于回退版本。



最终静态核对：本轮12份脚本语法及9份交付文档本地链接通过；新增元素资产、Rogue离弦SoundCue和两地图LFS属性已核验。最终只读进程检查未发现UnrealEditor、UnrealBuildTool或LiveCodingConsole。工作树清单只记录当前状态，不将原有未提交修改归为本轮成果。
