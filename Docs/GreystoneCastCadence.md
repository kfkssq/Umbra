# Greystone 技能1攻速时序（2026-12-07）

> 2026-12-08：以下固定阶段下限、相对计时与 .06 混合为历史实现，当前配置与实测以 [移动攻击更新](GreystoneMobileCombat.md) 为准。

范围仅斩切波（DA_BreachSlash）。不恢复资源消耗，不修改伤害、附魔、分支、投射物运动或官方 ABP。资源成本仍为 0；DA 冷却仍为 4 秒，项目 DefaultEngine.ini 的 `umbra.Skills.IgnoreCooldowns=1` 继续决定当前全局禁用冷却的行为。

## 配置与覆盖

编辑器实际读回：AM_SlashWave 使用 Attack_C_Slow 的 0～0.8 秒，UpperBody 槽。WindupEndTime=.10、StrikeTime=.175、WindupDuration=.50、PlayRate=.80。历史文档中的 .65 秒/.65 倍率不是本轮磁盘配置。

新增 DA → Timing → Attack Speed：`bScaleCastWithAttackSpeed` 默认 false，仅此 DA 开启；`CastPhaseMinimumSeconds` 的 X/Y/Z 分别是准备、挥剑至发波、收招的最低真实秒数，当前 .16/.06/.12。源动画分界继续由 WindupEndTime / StrikeTime / 蒙太奇总长决定。

每次激活读取 GAS AttackSpeed（防御性限制 .2～10），冻结本次三个阶段时长：`max(最低秒数, 基础时长/攻速)`。基础时长依次为 WindupDuration、(StrikeTime-WindupEndTime)/PlayRate、(Length-StrikeTime)/PlayRate。本次期间属性变化只影响下一次。释放回调同时设置释放源帧、恢复播放速率并调用既有 Strike；原有 GAS 伤害快照不变。低帧率阶段从实际转换时间开始，不追赶补发。技能状态由阶段完成结束，保留 ScopeLockCount 延迟 EndAbility。

| 攻速 | 准备 | 挥剑至释放 | 收招 | 发波延迟 | 理论整轮 |
| --- | --- | --- | --- | --- | --- |
| 1 | .500 | .09375 | .78125 | .59375 | 1.375 |
| 2 | .250 | .060 | .390625 | .310 | .700625 |
| 10 | .160 | .060 | .120 | .220 | .340 |

最大动画循环频率约 2.94 次/秒；输入调度、帧间隔及启用后的冷却可使实际频率更低。没有另增发波或伤害次数。AM_SlashWave 的 BlendIn/BlendOut 从 .25 调至 .06 秒，短于对应最低阶段；未改原动画、槽或 ABP 图。

覆盖顺序：C++ 默认 → 序列化 DA / 蒙太奇 → 显式运行 `Scripts/configure_greystone_cadence.py` 写入开关、最低时长及混合时间 → 运行时 GAS 攻速快照。脚本不覆盖现有四个基础时序值。旧 configure_slash_wave_windup.py 等历史重配脚本仍会改基础时序，不应无意重跑。

## 验证入口

使用关联 UE_5.8 的 UnrealEditor.exe，项目路径参数后加 `-ExecutePythonScript="C:/Users/kfkssq/Documents/Unreal Projects/Umbra/Scripts/smoke_greystone_cadence.py" -unattended -nosound`。脚本加载 L_Prototype，进入渲染 PIE，输出 Saved/GreystoneCadence/PIE/evidence.json 和连续帧。不要对已有未保存编辑器运行另一次配置/构建。

这是直接调用目标/攻击处理器的验证，不是实际键鼠输入验收。测试夹具 PrepareSkillTest 冻结敌人 AI/移动、目标血量设为 10000、资源设为 100、资源回复和暴击设为 0；另设置攻速、摆放目标并隔离硬件输入。全部仅在 PIE 生效，没有改冷却开关或加无敌。用例：1/2/10 倍、施放中改到 10 倍、前后取消、重复目标、10 FPS、后续施放。逐帧记录投射物唯一身份、时间、蒙太奇位置、权重、资源和清理。nosound 不构成音效试听。

自动化入口 `Umbra.Skills.CastCadence`；检查可读下限、极端速度限制、非法配置和正常倍率时序。

## 局部回退

行为回退：编辑器把 DA 的 Scale Cast With Attack Speed 关闭；恢复 AM_SlashWave 的两项 Blend Time 到 .25。原有 Windup/PlayRate 行为自动恢复。仅回退本轮代码时，参考 Saved/GreystoneCadence/Baseline 对照手工撤销新增字段/方法与分支，不能整体覆盖正在被其他工作修改的文件。不要通过文件系统替换 uasset，也不要 reset 工作树。

## 本轮结果

- UE 5.8.2 / UmbraEditor Win64 Development 完整构建成功；最终补丁构建记录 `Saved/GreystoneCadence/build-handoff.log`。`Umbra.Skills.` 自动化 15/15 成功，含新 CastCadence 测试。
- 渲染 PIE 9/9 通过。1/2/10 倍首次发波分别 .621/.335/.238 秒；施放中从 1 改为 10 仍为 .621 秒；10 FPS 下 .318 秒，没有补发。普通未取消用例各一波，释放前取消零波，释放后取消一波；重复请求仍仅一波。所有用例资源不变、结束后无投射物、蒙太奇停止，峰值蒙太奇权重均为 1。
- 原速连续 GIF：`Saved/GreystoneCadence/PIE/continuous.gif`，444 帧、约 40.93 秒，按实际游戏时间戳编码；证据 `PIE/evidence.json`、`summary.json`、`pie.log`。已检查正常准备姿势及高攻速连续准备/挥剑/出波帧；这不等同于完整人工操作手感验收。
- 初次 PIE 失败：锁敌未产生任何施放。定位到共享 TryWavePrimaryAttack 把非弓目标 Actor 传给仅接受弓 Actor 的服务器校验；已改为仅弓携带 Actor，斩切波仍传已验证目标位置。失败记录保留 `failed-actor-handoff.json/.log`，修复后以上 9/9 为新进程结果。
- 未验证：真实键鼠连续自动攻击、移动中的本轮攻速手感、死亡/真实眩晕的实机回归、多人、打包及音效试听。保留相关中断代码不等同于这些用例已测试。启动日志仍有既有 AutomationTest Condition failed / 旧 Rig 类缺失等警告；不宣称零日志错误。
