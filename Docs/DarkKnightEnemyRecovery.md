# Dark Knight 敌人恢复流程

## 范围与资源

首版使用 Dark Knight Male and Female 的男角色（含剑），继承 `AUmbraEnemyCharacter`，复用现有 GAS、受伤、死亡、AI 和奖励逻辑。

- 敌人：`/Game/Enemies/DarkKnight/BP_Enemy_DarkKnight`
- 动画图：`/Game/Enemies/DarkKnight/Animation/ABP_DarkKnight`
- 配置：`/Game/Enemies/DarkKnight/DA_DarkKnightRecovery`
- 独立测试地图：`/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery`
- 原素材：[角色导入记录](DarkKnightMaleFemaleImport.md)、[动作导入记录](UndeadKnightHitReactionImport.md)。采购/下载来源不等同于许可证明，沿用原导入记录的许可状态。

不覆盖原敌人，也不修改供应商动画。地图放置的是关闭 AI 的测试靶；敌人蓝图默认启用 AI，可放入已有导航的关卡。女角色、多方向差异动画、布料精修不在首版验收内。

## 规则与配置顺序

`UUmbraEnemyControlComponent` 持有权威阶段，复制阶段、开始时间、时长和修订号；`UUmbraEnemyRecoveryAnimInstance` 只读取并驱动 ABP 的 Sequence Evaluator。普通移动与攻击依旧经过 DefaultSlot。

- Knockback → None：扫掠碰撞位移，逐渐减速，地面探测拒绝跨出边缘。
- FallingDown → Downed → GettingUp → None。
- Airborne → 实际着地 → Landing → Downed → GettingUp → None；不靠四秒计时器在空中恢复行走。
- 控制中取消攻击和导航，持有自己的 Stunned tag；结束只移除自己添加的计数。
- 重复倒地、普通击飞不会刷新恢复流程。熔岩爆发可明确打断地面倒地阶段，起身仍不可打断。
- 冰冻暂停恢复阶段；死亡释放控制且不会起身。倒地期间死亡保留当前姿势；空中死亡保留重力至着地。
- Profile 为空或不完整时沿用旧敌人控制；所有六段必须是同骨骼、非 additive 动画。

参数由敌人 CrowdControl 的 RecoveryProfile 指定：倒地停留默认 0.8 秒，击退时长 0.55 秒，击退上限 650 cm/s，击飞上限 1400 cm/s。技能显式 HoldDuration 覆盖默认停留，最终限幅 0–5 秒；请求速度最后受敌人配置上限限制。动画阶段时长来自序列本身。

`UmbraRecoveryLava` 落地调用 Knockdown，爆发调用可打断地面恢复的 Launch；`UmbraRockSmashImpact` 对 opt-in 敌人通过控制组件击飞。Knockback 为可调用接口，本次不擅自为所有普通攻击添加位移。

## 动作制作

使用 Manny → 男骑士 IK Rig/Retargeter，在项目派生副本上取消 additive 标记后重定向。原始 raw track 是绝对姿势，随后裁剪并清除 root 平移和旋转，防止与胶囊位移重复。保留骨盆和四肢动作。

Explosion Front 的长动画包含倒地及真实起身，因此没有倒放死亡动画。裁剪范围（源秒）：Knockdown 0.75–3.5 / 1.8 倍；Airborne 1.05–1.5；Landing 1.5–3.5 / 1.6 倍；Downed 3.5–3.6；GetUp 8–11.5 / 1.3 倍。击退使用 Heavy Front Chest 0.75–2.0。当前为单方向原型，需要按实际攻击方向扩展时新增配置，不修改原文件。

生成脚本：`Scripts/retarget_dark_knight_recovery.py`、`Scripts/configure_dark_knight_recovery.py`。编辑器辅助库仅在 `/Game/Enemies/DarkKnight/` 创建或修复项目派生资源；不编辑供应商资源。Montage 使用唯一的 DefaultSlot、Default 播放分段，攻击判定 Notify 窗口为 0.35–0.65 秒（首版，后续可在编辑器微调）。

重定向源不携带该角色武器的正确 IK 子骨骼关系。派生动画额外从男角色 Idle Alert 提取握持偏移，将 ik_hand_gun / ik_hand_r / ik_hand_l 跟随当前手部，修复剑脱离角色的问题。血条沿用现有 WBP_EnemyHealthBar_01，伤害音效表面设为项目 SurfaceType2（金属）。

## 验证

构建：关联 UE 5.8.2 的 UmbraEditor Win64 Development 已通过（完整构建链，非 Live Coding）。编辑器已生成六段序列、Profile、ABP、三个 Montage、攻击 Ability BP、敌人 BP 和独立地图；生成日志有 `DARK_KNIGHT_CONFIGURED`。

PIE 验证脚本：`Scripts/smoke_dark_knight_recovery.py`；报告与截图位于 `Saved/DarkKnightRecovery/`。最终渲染 PIE 已通过 21 项断言：状态图激活、倒地与真实起身、重复倒地不重置、恢复行走、击退位移与撞墙阻挡、击飞与落地恢复、冰冻暂停及解冻继续、低重力滞空超过四秒仍保持 Airborne、长滞空后恢复、倒地死亡保留姿势。截图已人工检查倒地、起身及武器位置。

尚未验证：多人延迟/重连、女角色、全方向反应、复杂台阶/斜坡、所有护甲组合及布料。测试地图不代表最终关卡摆放。

资源检查：21 个项目资源，缺失引用 0、重定向器 0，全部匹配 Git LFS。报告 Saved/DarkKnightRecovery/verification.json。

现有回归测试 Umbra.Combat.EnemyDefenses、Umbra.Combat.ElementalStatuses 均 Success（2/2）；报告 Saved/DarkKnightRecovery/Automation。启动日志仍含项目已有的 Condition failed 自检消息、旧 Paragon 输入映射和 Python 重名警告，因此不能把整个启动日志称为零警告。测试报告本身通过。



最终战斗 PIE：`Scripts/smoke_dark_knight_combat.py` 的 7 项断言全部通过：原生普攻经 GAS 结算伤害、倒地中不继续造成攻击伤害、倒地保持受控、起身后恢复攻击、空中死亡保持终止状态、尸体真正落地、落地后禁用移动。报告 `Saved/DarkKnightRecovery/combat-pie.json`。与恢复流程合计 28 项 PIE 断言通过。

复测步骤：打开 `L_DarkKnightRecovery`，使用现有落地/熔岩/落岩技能检查被动靶；击退可通过 CrowdControl.Knockback 接口触发。自动化使用对应 UE 的 `-ExecutePythonScript=<绝对路径>/Scripts/smoke_dark_knight_recovery.py` 和 `smoke_dark_knight_combat.py`；脚本创建的摄像机、墙体和测试数据仅用于该次 PIE，不保存到关卡。批量生成脚本属于明确的配置工具，会重新写入本功能配置，不用于保留手工调参后的日常复测。
