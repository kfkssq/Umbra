# 游侠基础与冰火毒箭矢对比

最新进展见 [游侠快射与技能变异](RogueSkillVariants.md)：后续授权已将四个变异接入正式技能树，并调整基础快射可读性、修复发射队列与取消清理。下方“巨箭仅候选”是该阶段的历史边界。

## 2026-12-07 尾迹、配色与命中分阶段修正（上一阶段）

本节覆盖下方早期配置说明。普通版保留已选主体，毒穿射仍为 N；巨箭仅在录制进程中覆盖视觉参数，不保存到正式技能树。没有购买或导入新包，没有改伤害规则、冷却、动画图或摄像机资产。

1. 尾迹：新增 AUmbraArrowTrail，沿真实箭矢经过的位置生成独立轨迹，箭体不再通过整体放大承担长尾。箭销毁后已有路径短暂消退，停止向前延伸；退图立即清理。无碰撞、无伤害、非复制的本地表现。每箭最多 24 个平面段，尚未性能压测。
2. 配色：普通穿射/普通命中使用 ProjectileHitVFX 的项目内材质与 Niagara 副本，限制发光并去色，供应商原件不变。毒快射 VenomDart 的 User._ColorHUe=.25，毒命中 User.ColorHue=.5；毒穿射 N 保留原绿。实机毒命中为青绿色，仍需用户确认与主体的色相差异是否可接受。
3. 强度：巨箭主体从前轮 2.5 缩至 1.7，独立长尾增强，命中尺寸从普通 .35 提至候选 .65。命中位置与结算触发不改；不把增大视觉当作新增伤害或范围。

| 配置 | 长度上限 cm | 消退秒 | 宽度 cm |
|---|---:|---:|---:|
| 普通快射基础（附魔各系宽 7） | 220 | .12 | 9 |
| 普通穿射基础 | 350 | .18 | 16 |
| 普通穿射火/毒 | 350 | .18 | 12 |
| 普通穿射冰 | 450 | .22 | 18 |
| 巨箭候选基础/火/毒 | 750 | .32 | 24 |
| 巨箭候选冰 | 750 | .32 | 32 |

配置来源：DA_RapidFire / DA_PenetratingShot 的 ArrowBaseVisual / ArrowSchoolVisuals，逐学派覆盖基础配置；巨箭录制夹具仅在内存最后覆盖。TrailMaterial/TrailMesh/TrailColor/TrailLength/TrailSeconds/TrailWidth 独立于 Flight 的 Scale。M_ArrowPath 是项目自建渐变平面材质。长度受真实已飞行距离和年龄共同限制，不预先画出未飞过路径。

普通箭的发白来自原 Niagara 的高亮材质；只改色相不能去除。最终保留原形状，在项目副本的最终材质颜色输出去色并限制亮度为 .6。作者工具同时处理 Niagara 用户材质绑定、MIC 缓存和 Mesh 空覆盖回退，防止原材质继续渲染。build-fallback.log 构建成功，neutral.json 实读确认所有非血液材质都指向副本。TrailPolish05 四组实机确认蓝紫光边消失，快射三箭、穿射单箭、薄墙阻挡、恢复后零尾迹；源帧及原速 GIF 保留。普通主体仍为浅灰的原始特效形状，并非新增实体金属箭模型；不应表述成完全写实。

普通尾迹最后一轮对比度候选为线性色 (.06,.075,.09)，与浅灰箭体分开；TrailPolish06 尝试保存时被另一个聊天的 UE 自动发布进程占用（Error 32），断言退出，未关闭其他编辑器。等其发布及后续 smoke 进程自动退出后才启动 TrailPolish07，不把失败录制当作通过。

TrailPolish07 最终保存与四组连续 PIE 完成，error 为空；快射记录三箭，普通穿射/巨箭/薄墙各单箭，四组 trails_after_recovery 均为 0，原速 GIF 已打包。最终基础对比使用本目录，冰/火/毒使用 TrailPolish02 对应片段。普通箭尾迹已改成深灰，在浅色地面与浅灰箭体区分；深色关卡背景尚未验证。整体属于待用户美术验收的第一版，不声称所有场景可读性或暗黑原版还原已经通过。

TrailPolish07 最终保存与四组连续 PIE 完成，error 为空；快射记录三箭，普通穿射/巨箭/薄墙各单箭，四组 trails_after_recovery 均为 0，原速 GIF 已打包。最终基础对比使用本目录，冰/火/毒使用 TrailPolish02 对应片段。普通箭尾迹已改成深灰，在浅色地面与浅灰箭体区分；深色关卡背景尚未验证。整体属于待用户美术验收的第一版，不声称所有场景可读性或暗黑原版还原已经通过。

可重放脚本顺序：匹配 UE 执行 configure_rogue_trail_polish.py，再执行 configure_rogue_neutral_arrow.py；前者负责路径及毒色，后者负责基础材质副本。禁止直接编辑 uasset。录制设置 UMBRA_GIANT_REVIEW=1、UMBRA_TRAIL_POLISH=1、UMBRA_ARROW_TAKE 为新目录，执行 record_rogue_arrow_comparison.py。可加 UMBRA_NEUTRAL_REVIEW=1 仅录四组未附魔/薄墙。巨箭效果只在此模式中生效。打包脚本 package_rogue_giant_review.py 保留真实采样时间，不补帧、不慢放。

验证：完整构建成功，见 Saved/RogueTrailPolish/build2.log、build-authoring.log、build-mic2.log、build-binding.log。TrailPolish02 完成 11 个 PIE 用例，普通与毒快射均三箭，其余单箭，各用例恢复后残留尾迹数为零；薄墙 2 cm 阻挡实箭。冰/火/毒普通与巨箭连续片段已保存。训练目标生命始终 1000，因此本轮不构成伤害结算验证。nosound，未试听。移动靶、取消、联网、打包及性能未回归。

失败与限制保留：TrailPolish01 冷启动快射日志只生成两箭，预热后 TrailPolish02 三箭；本轮未修复低帧率队列，不能据此称冷启动问题已解决。最初普通箭 hue-only 修正变粉，已撤销该参数；TrailPolish02/03 普通箭仍有蓝紫边缘，不作颜色修正成功证据。材质副本审计表明还需处理 Mesh 空材质覆盖的回退，最终录像状态见后续记录。PoisonColorAudit01 仅完成飞行四个色阶，在命中阶段因 World 无效中止；只使用已完成的绿色飞行样本，不声称完整色板通过。

回退：用匹配 UE 从 Rollback/DA_RapidFire_BeforeTrailPolish、DA_PenetratingShot_BeforeTrailPolish 仅恢复对应视觉字段，勿覆盖整份 DA。单独停用独立尾迹可把对应 TrailMaterial 置空。源码磁盘基线和 SHA256 在 Saved/RogueTrailPolish/Baseline，按实际差异撤回，不以 HEAD 覆盖。新增项目副本可以保留为未引用资产，无需删除或迁移源包。

## 2026-12-07 用户选定 N 与巨箭表现候选

- 正式毒穿射 Flight 改为 `/Game/Asset/ProjectileHitVFX/NS/NS_MagicLanceShuriken`（N）。用匹配 UE 保存；N-configuration.json 的前后对比证明学校表只改变这一引用。普通版其他主体、大小、命中效果及快射均未重新配置。特别是毒命中仍为原 NS_Hit_Poison，不随主体擅自改色。
- 当前不存在穿射巨箭运行时分支；用户明确选择先做四种表现候选，不接技能树。本轮不新增 C++ 或构建。之前 FlightFloatParameters 已能从当前模块实读，不以本轮冒充其构建验证。
- `Scripts/record_rogue_arrow_comparison.py` 的 `UMBRA_GIANT_REVIEW=1` 模式先录正式普通毒 N，再在独立进程内临时把穿射基础/冰/火/毒视觉 Scale 设为 2.5；火 FlightFloatParameters.User.Tail 从原 1.6 改为 3.2。使用原 Niagara 尺寸参数、原形态和原颜色，不保存这些巨箭参数到 DA。正常伤害、速度、碰撞半径、冷却、施放动作保持现状，这不是完整 Ballista 规则。
- 证据：`Saved/RogueArrowComparison/Giant01/evidence.json`、连续帧和 5 段 GIF；`Saved/RogueGiantArrow/N-configuration.json`、`Giant01.log`。每次真实生成 1 枚 AUmbraArrow；训练目标生命保持 1000，不能作为伤害结算验证。无声，未试听；薄墙、移动靶、多人未在本轮回归。
- 视觉观察：未附魔箭可读到长的箭头/箭尾连接；火与毒 N 长尾明显；冰仍以大冰晶主体为主，尾迹辨识度相对弱。未宣称四种已达最终视觉验收或完全还原参考。当前原箭销毁仍会终止附着系统，独立尾迹消退生命周期未在本轮新增。
- `Scripts/package_rogue_giant_review.py` 为每次施放截取施放前 .8 秒至后 2.2 秒的连续帧，保持实际帧间隔、不补帧、不慢放；完整包含冷却等待的原始帧仍保留。
- 复录：在独立匹配 UE 启动上述录制脚本前设置 UMBRA_GIANT_REVIEW=1、UMBRA_ARROW_TAKE 为新的目录名；不要在用户未保存窗口中运行。N 回退副本 `/Game/Skills/Rogue/ArrowComparison/Rollback/DA_PenetratingShot_BeforeN`，只恢复 Poison 行 Flight，不覆盖整份正式 DA。
- 第二轮 Giant02：冰巨箭在预览脚本首次检测到真实箭矢时附加原 `NS_SlashTrail_Ice`，其余维持 Giant01。附加系统仅为表现夹具、不保存 DA，未声称已接入发射时刻的正式运行时。蓝色细尾与碎冰可见，但主冰晶仍占主要面积；需要与另外三类比较验收。交付媒体在 `Saved/RogueArrowComparison/Giant02/`，5 段约 3 秒原速连续片段；完整原帧保留。两轮五次施放均记录每箭经过两个目标；不将碰撞日志等同于伤害结算。

2026-12-06，按用户要求仅使用已有素材；穿射首轮使用原 ProjectileHitVFX Niagara 完整飞行系统。没有购买或导入新包。

## 配置与运行边界

`DA_RapidFire`、`DA_PenetratingShot` 的 ArrowBaseVisual / ArrowSchoolVisuals 配置飞行系统、命中系统、相对旋转、视觉缩放和实体箭显示。学派读取能力传入的 SkillDamage 施放快照并复制给客户端；不在飞行时重新读取装备。不改变原有 GAS、连续扫掠、墙体阻挡、穿透逐目标去重、资源和冷却。

无对应学派行回退 ArrowBaseVisual；没有 Niagara 飞行配置时继续使用旧 Cascade / 实体箭。基础快射保留 Sparrow 箭，穿射基础使用 NS_Arrow；冰、火、毒分别使用已有 NS_IceCrystal、NS_FireBall、NS_VenomDart，命中为 NS_Hit_Ice_01、NS_Hit_Fire_01、NS_Hit_Poison。供应商 Blueprint 不运行，其移动与伤害逻辑不进入游戏。Niagara User.AudioOn 关闭，声音仍归中央架构；ShowCaseMode 关闭。

第一版快射飞行缩放为冰 .28、火 .18、毒 .28，保留实体箭；穿射原系统缩放 1，替代实体箭；命中缩放 .35。这些是待连续画面审查的外观参数，不代表已通过美术验收。它们不改变碰撞半径。

实读快射三箭、间隔 .4 秒、冷却 4 秒；穿射冷却 6 秒、速度 3200 cm/s。本轮没有将其改成 S13 的箭数或新增弹射/分裂规则。

## 入口与证据

- 地图：`/Game/Characters/Rogue/Maps/L_SparrowPrototype`，技能槽 1 / 2。
- 只读审计：`Scripts/audit_rogue_arrow_comparison.py`；结果 `Saved/RogueArrowComparison/audit.json`。
- 资源配置：`Scripts/configure_rogue_arrow_comparison.py`；结果 `configuration.json`。
- 连续 PIE：`Scripts/record_rogue_arrow_comparison.py`。环境变量 UMBRA_ARROW_TAKE 必须指定新的目录名；录制不保存地图。使用原有装备测试接口配置临时学派，仍通过能力释放、正常冷却及真实箭矢运行。测试目标为现有地图目标，没有直接改写生命、伤害、闪避或无敌。
- 录像打包：`Scripts/package_rogue_arrow_comparison.py <take目录>`；按实际帧时间生成 GIF，不补帧、不加速。需要 Pillow。

## 验证状态

完整 UmbraEditor Win64 Development 构建通过（build.log、build-audio.log）。UE 5.8.2 命令行配置成功，0 错误，3 条既有警告。Take01 因脚本尝试读取非 Python 暴露的私有属性退出，保留失败证据；不能用于验收。

Take03 完成 8 个实际能力用例，快射每种 3 箭、穿射每种 1 箭；Niagara 组件引用与配置匹配。完整帧序列生成 RapidFire.gif（32.56 秒）和 PenetratingShot.gif（32.99 秒），位于 Saved/RogueArrowComparison/Take03/。录制按实际采样时间播放，无补帧。录制会降低运行帧率，不能将该录像当作稳定 30 FPS 性能证明。

build-size.log 完整构建通过；尺寸优先乘到原系统 User._Size（世界空间粒子不完全响应组件缩放），无该参数时使用组件缩放。关闭 User.NoLaunchVFX 对应的额外离弦爆闪。Take03 仍有快射附魔过淡、毒箭默认偏蓝问题；已查看各类发射连续采样帧，不予最终视觉通过。穿射基础/冰/火记录到先后经过两个目标，毒穿射该轮未记录目标碰撞，不能声称全部四种穿透验证通过。所有目标生命前后均 1000，本次不是伤害结算验收。

后续候选已写入源码/配置脚本：FlightFloatParameters / ImpactFloatParameters 允许 DA 配置原系统公开参数；毒飞行 User._ColorHUe 候选 .5；快射尺寸候选冰 .65、火 .5、毒 .65。它们尚未构建/写入 DA/录制，不能混同于 Take03 实际画面。完整构建被进程保护主动中止：检测到非录制用普通编辑器窗口，未关闭或保存该窗口；用户表示将保存关闭后通知。等待确认后继续，不绕 Live Coding 锁。

nosound 录制不代表试听。多人网络、薄墙/移动靶/取消回归及全部 Umbra 自动化未验证。学派通过既有测试装备接口临时配置，不代表正常装备获取流程验收。正式当前 ABP 实例为 ABP_SparrowTravelStep6_EvadeNative，本轮未修改动画图。

## 回退

配置前由 UE 保存两份 DA 副本到 `/Game/Skills/Rogue/ArrowComparison/Rollback/`。仅需关闭编辑器后通过匹配 UE 将两项 DA 的 ArrowBaseVisual / ArrowSchoolVisuals 恢复为回退副本对应值；不要替换整份文件以覆盖之后的其他调参。

源代码改动前磁盘基线及 SHA256 在 `Saved/RogueArrowComparison/`，仅逐段撤回本轮箭矢视觉差异，不用 HEAD 覆盖工作树。供应商文件、Sparrow ABP、头像、披风和手工摄像机均未在本轮修改。
