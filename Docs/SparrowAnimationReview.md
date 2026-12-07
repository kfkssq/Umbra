# Sparrow 动画审查第一批

> 后续：用户已指定连射、穿透射击、箭雨并授权接入角色；实际选段、节奏和验证见 [SparrowImplementation](SparrowImplementation.md)。以下“待确认”描述保留为首批审查历史。

2026-11-29。接续 [远程游侠方案](SparrowRoguePlan.md)。用户要求先看实际动画再决定技能；后续明确不再使用 computer-use。本批最终结果通过 UE5.8.2 离屏 Python 渲染取得，无鼠标键盘操作。所有技能设计仍待用户确认。

## 已读取与已展示

读取 `/Game/ParagonSparrow` 共155项动画资源：152个 AnimSequence、3个 AnimMontage；读取错误0。文件清单与属性报告在 `Saved/RogueReview/Game_ParagonSparrow_animations.json`。这不表示155项已全部视觉验收。

本批渲染24项：23个有时长的动作预览和1个单帧姿势。另1项 Q_Ability_Targeting 因为是叠加姿势，明确跳过独立播放。最终帧、结果与动图均在 `Saved/RogueReview/Final/`；上一层旧帧属于失败调试结果，不用于审查。

| 展示组 | 文件 | 覆盖 |
| --- | --- | --- |
| 普攻 | 01_primary.gif | Primary_Fire_Slow / Med / Fast |
| 移动 | 02_movement.gif | Jog 前后左右、前向起停、Sprint前后、Idle、左右90度转身、前向180度转向 |
| 拉弓与辅助动作 | 03_bow_skills.gif | RMB_Drawback / Loop / Fire、Q_Ability、Cast、Bound单帧 |
| R射击动作 | 04_r_skills.gif | R_Ability_Slow_Fire / Med_Fire / Fast_Fire |

展示保留源时间轴，按20fps采样。短动作结束后停在最后采样帧，等待整组重新开始；最长动作结束后整组停留0.7秒。Idle仅截取前3秒（完整资源10秒），Bound为约0.033秒单帧姿势。固定侧前方镜头；不补偿根位移，不移动角色Actor来模拟实际寻路或技能位移。亮色检查灯光用于动作轮廓，不作为最终材质/曝光验收。

## 实际观察与设计边界

| 动作 | 属性/画面证据 | 后续可讨论的方向，尚未批准 |
| --- | --- | --- |
| Primary_Fire_Slow / Med / Fast | 时长1.0 / 1.0 / 0.6秒；可见拉弦与收招节奏，不能仅凭Slow/Med名称认为总时长不同 | 选普通射击基准；攻速如何切换或缩放另外审核 |
| Jog组 | 持弓瞄准姿态下的前后/横向步态、起停动作 | 战斗移动；不证明已实现移动射击或无滑步混合 |
| Sprint组 | 相比Jog，持弓位置降低、摆腿幅度变化 | 移动状态切换候选，待主视角与移速匹配 |
| RMB_Drawback / Loop / Fire | 2.467 / 0.667 / 1.867秒；分别可见拉弓、保持、释放收招 | 可讨论蓄力或重射；不能直接把整个Fire时长当作伤害延迟 |
| Q_Ability | 1.7秒，明显抬弓然后恢复 | 可讨论向上发射/范围落箭的起手；箭雨机制、投射物与特效尚不存在 |
| R_Ability_Slow / Med / Fast_Fire | 1.0 / 1.0 / 0.6秒，横持弓射击，与普通竖弓有可见区别 | 可讨论强化射击、散射或连射；箭数、穿透和目标规则不能由动作直接推出 |
| Cast | 1.133秒，可见抬手动作 | 可讨论灌注或辅助施法，不自动建立增益或元素机制 |
| Bound | 0.033秒，静态姿势 | 不作为翻滚/后撤/跃迁动作 |

`Q_Ability_Targeting`、`R_Ability_Additive` 均为约0.033秒的 Local Space 叠加姿势，引用 `idle` 作为基础序列；不独立播放来冒充完整技能。Primary/R 的 MSA 变体属于叠加动画，需要正确基础姿势与混合图。此批展示对应完整动作，叠加混合及 AimOffset 仍待后续审查。

原 `Primary_Fire_Med_Montage` 和 `Q_Ability_Montage` 各有 `SaveAttack`、`ResetCombo` 通知；这不是 Umbra 现成的放箭/伤害通知。离弦时间、取消窗口、弓箭挂点、发射位置及实际伤害时刻后续逐帧确认，不能将示意预览作为已实现战斗。

## 验证与限制

- 最终脚本 `Scripts/preview_sparrow_review.py` 在新的未保存空场景里创建临时角色、灯光及SceneCapture；只写 Saved 图片/JSON，不调用资产或地图保存。
- 使用 `set_position` 设置源动画时间，再通过 `override_animation_data` 触发骨骼刷新；记录右手位置样本，防止编辑器不Tick导致导出静态参考姿势。打包脚本检查帧数与动态帧差异。
- 已检查最终普攻帧，以及移动、RMB/Q/Cast、R组的多时刻接触表。GIF由真实渲染帧合成，没有合成新动作或改变源动画速度。无游戏逻辑、箭矢飞行、技能特效或声效。
- 初轮出现普通动画枚举识别错误、动画编辑器打开时访问违规、编辑器骨骼不刷新，以及可选性能设置的Python访问错误；最终版本修正并改为离屏流程。旧失败画面不能作为完成证据。
- 日志存在既有第三方资源、旧输入轴等警告和渲染线程控制台变量警告，不宣称全日志无警告。未做C++构建、PIE战斗、多人、Cook或性能验收，也没有配置Rogue技能。
- 下一次用户先看完整动作，再选择首个技能方向。普通射击动作、皮肤、移动射击、连射/穿透/散射、灌注和位移均没有被本轮预览自动批准。
