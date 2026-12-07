# 敌人受击震退重设计（2026-11-30）

## 实测原因

旧骑士/骷髅 Knockback 都取自 HeavyFront 的 0.75–2.0 秒片段。这不是完整站立受击循环：骑士派生片段长1.267秒，头部组件空间高度从159.52cm持续下降到88.21cm、骨盆从94.28降到53.64，截断时仍在失衡下沉。运行时又把它压进0.55秒（约2.3倍播放），结束即切待机，出现蹲倒后弹起。证据 `Saved/EnemyKnockback/audit.json`，脚本 `Scripts/audit_enemy_knockback.py`。

旧移动以500cm/s线性衰减、覆盖整个0.55秒，理想位移137.5cm；与固定脚步不匹配。所有来向都播放同一个正面动作。控制结束时动画实例立即将 Sequence 清空、时间归零，但图中的 Bool Blend 仍需混合出旧姿态，可能经过参考姿态产生额外突变。

直接重定向完整站立受击到骷髅后，又测出姿态基准不同：骷髅原生待机头部相对胶囊中心约62–65cm，骑士站姿重定向后约82cm，0.1秒混合中单帧高度变化可达10cm（精英12cm）。因此只更换片段不足以验收，必须同时匹配骷髅自己的待机基准。

## 当前设计

- 普通受击为短促震退：先受力，再回摆、站稳。使用 DarkKnightMaleFemale 包内完整 `Anim_DKM_Hit_Alert_Fwd/Bwd/Left/Right`，保留原速与完整收尾（0.833/1.033秒）。骷髅通过现有 Knight→Skeleton IK Retargeter 生成同方向独立副本；所有保存仅在项目 Enemies 目录。
- 骷髅再经 `BakeRecoilOnIdle` 把每骨骼相对于片段首帧的旋转/平移/缩放变化烘焙到包内原生 Idle 首帧站姿，生成 `A_SK_Recoil*Matched`。这保留受击动态而不强行挺直骷髅。源/重定向/匹配结果均保留，可检查与回退。
- 根据世界受力相对敌人当前朝向选择正面、背面、左侧、右侧来击，方向在控制开始时捕获并复制；不将敌人旋转朝向攻击者。四方向为离散选择，斜向按主轴选择，不宣称连续八方向动作。
- 默认普通受击速度200cm/s，移动只在前0.16秒线性减速，位移16cm；随后胶囊停住，身体完成回摆。源素材双脚原地支撑，因此采用小幅震退，而非伪装成大跨步退行。技能显式速度仍生效，受 profile 的650cm/s上限约束，对应当前最长52cm短冲量；需要远距离击退/拖拽应另配合适的移动动画。
- 每帧使用减速曲线的积分差计算位移，保留扫掠碰撞和地面可行走检查，消除末帧丢距离/帧率差异。冻结时动作与位移共同暂停，解冻继续；死亡、坚韧/霸体门控不改。
- 混合退出期间保留最后有效的动画与采样时间，仅切换 `bControlPose`。不再清空正在混合的姿态，也不再倒回动作首帧。

## 配置来源与覆盖顺序

1. `UUmbraEnemyControlComponent::BrokenPoiseKnockbackSpeed`：被真实结算触发的默认震退速度，四种 BP 及 ARPG 骑士基类覆盖为200cm/s。技能 `HorizontalSpeed` 显式值优先于默认速度；最终由 RecoveryProfile.MaxKnockbackSpeed 限制。
2. `DA_DarkKnightRecovery`、`DA_SkeletonRecovery`：Knockback 为正面来击及缺失方向回退；新增 KnockbackFromBack/Left/Right。可选方向必须同骨架、非叠加且长度有效，否则回退正面片段。
3. `KnockbackDuration=0` 表示按选中片段实际时长；正值仍保留旧的时长覆盖行为。`KnockbackTravelDuration=.16` 表示移动阶段秒数，最多为控制时长；0保留旧的整段移动。C++默认不强制迁移其他敌人 profile。
4. 骑士使用 `Animation/A_DK_Recoil*`，骷髅最终使用 `Animation/A_SK_Recoil*Matched`；旧 Knockback 动画及未匹配的完整副本保留用于对照，未删除。骷髅 Retarget/A_Source_Recoil* 与 A_SK_Recoil* 记录来源和中间结果。

完整再生成时，先执行已有骑士/骷髅配置脚本，**最后执行 `Scripts/configure_enemy_recoil.py`**，以免旧脚本重新选择被替代的 Heavy 片段。地图布局、敌人数及 AI关闭保持原设置。

## 验证

完整 UmbraEditor Win64 Development 构建通过；最终资产生成报告 `Saved/EnemyKnockback/authoring.json` 通过。

`Scripts/smoke_enemy_recoil.py` 最终渲染 PIE：346项检查、32组（四类型×四方向×30/120帧率上限）全部通过，最终编辑器进程退出码0。每组实测位移约16.000cm，0.2秒后不再移动；方向选择、朝向保持、完整恢复、退出保留动画、无半截蹲倒均通过。扫掠碰墙、冻结时位置/动画时间暂停、解冻结束通过。证据 `Saved/EnemyKnockback/pie.json`、`pie-final.log` 及各类型 ready/impact/settle 截图。

姿态采样：相邻采样的头部高度最大变化，骑士普通1.31cm、精英1.57cm，匹配后的骷髅普通1.87cm、精英2.71cm；此前未匹配骷髅为约10/12cm。截图已人工查看：骷髅保留佝偻姿态，武器保持持握；普通/精英体型与方阵保持。该指标用于检查突变，不等于逐帧美术验收。

四类型完整控制链回归：`Scripts/smoke_knight_skeleton.py` 的163项断言通过，覆盖普通/精英属性、完整坚韧保护、击倒→倒地→起身、击飞→落地→起身、寻路追击与实际伤害、倒地死亡。证据复制到 `Saved/EnemyKnockback/recovery-pie.json`。该旧脚本在断言完成后同帧 EndPIE/Quit 触发 `GameViewport.IsUnique()` 视口销毁断言；已同步修正为等待PIE结束后再关闭，与已干净退出的震退测试使用同一顺序，另做轻量生命周期确认。

轻量生命周期确认通过，退出码0：仍重载36只敌人并检查配置，跳过已完成的战斗序列，调用修正后的相同结束逻辑；证据 `Saved/EnemyKnockback/teardown.json`、`teardown.log`。没有将这次轻量检查冒充完整战斗重跑。

`Umbra.Combat.EnemyDefenses`、`Umbra.Combat.EnemyPoise` 两项自动化 Success、0失败、进程退出码0。Poise 测试仍报告原有 `Missing DamageImpact form=2 style=0 surface=2` 音频映射警告，见 `Saved/EnemyKnockback/Automation/`。

未验证多人复制、网络延迟、打包及全部技能连击组合；16cm为本次原型默认值，远距离击退不属于本套站立震退动作的适用范围。

## 2026-12-05 牵引失衡动作候选（待审核，未绑定）

`Scripts/preview_drag_candidates.py` 在未保存的 L_Prototype 场景生成骑士、骷髅各三组候选。对比图 `Saved/DragCandidates/candidates.png` 从左到右 A/B/C，上排骷髅、下排骑士。

- A：A_DK_RecoilFront / A_SK_RecoilFrontMatched，0.833秒，轻踉跄，持续受控感较弱。
- B：A_DK_Knockback / A_SK_Knockback，1.267秒，来自现有 HeavyFront，适合进入失衡；后半段下沉，不建议整段循环。
- C：A_DK_RecoilBack / A_SK_RecoilBackMatched，1.033秒，前倾失衡，可作为拖拽姿态候选，仍需选段与过渡验证。

本次通过编辑器检查六个 AnimSequence 与实际敌人骨架匹配、非叠加动画、Root Motion 关闭，并采样头/骨盆/双脚骨骼；证据 audit.json。渲染 PIE 生成一张静态对比图并启动0.65倍速原片段循环供查看（最多五分钟），无录制、无连续截图。循环只是素材比较，不能当作最终拖行质量验证。静态姿态已查看；未验证最终拖拽过渡、足部接触和 AI 控制链。未保存资产或地图，未更改正式绑定，不需要 C++ 构建。本轮预览不覆盖上文历史自动化验证。

### 2026-12-05 B 开场 + C 姿态：实际牵引临时预览

用户批准以 B 的失衡开场搭配 C，先审核、不录像。脚本 `Scripts/preview_drag_pull_bc.py` 通过匹配版本编辑器生成独立 Review/Pull/A_DK_DragBCReview、A_SK_DragBCReview，不改原始动画、正式 ABP、敌人蓝图或地图。前0.24秒选取 B，0.24–0.4秒混合至 C 的0.25秒姿态；0.4–1秒仅在 C 邻近时间段轻微变化；1–1.5秒恢复原生站姿。根运动关闭，实际位移由现有 BeginPullReview → CrowdControl.Pull 完成，参数500cm/s、1400cm/s²、1秒、停止半径150cm。PIE 临时使用单动画播放，恢复后还原正式 ABP；这不是正式动画状态机接入。

已验证：骑士与骷髅的0/180/90/45度四种朝向均进入控制、各移动约367.23cm、控制按时解除；证据 Saved/DragPullReview/result.json。首轮测试准备函数关闭移动导致调用失败，补回 actor tick 与 Walking 后四方向检查通过。预览以30fps循环运行，最多10分钟，可手动停止PIE；不截图、不录像。未验证最终美术自然度、AI交战、异常中断、联机或完整技能5施放链；恢复片段在本临时场景额外展示0.5秒，不改变正式控制时长。没有 C++ 变更或构建。
