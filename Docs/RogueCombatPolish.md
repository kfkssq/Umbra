# Rogue 战斗优化：夜间交付与验收

> 2026-11-30 设计修订：用户选定新版暗黑4「7箭＋基础2次弹射」及新版技能变体。后续制作以 [RogueRangedSkillsDesign](RogueRangedSkillsDesign.md) 为准。下文三箭、逐箭扣费、固定间隔和长起手穿射保留为现有实现/历史证据，不再代表目标设计；新版尚未实装。

2026-11-30。此文为 B 交给 A 的文档草稿；**批次 READY 表示可审查，不表示已构建、已应用或视觉通过**。正式状态以各批 REVIEW、A 的本次构建与 RuntimeEvidence 为准，旧 Progress 历史记录不能代替此次验收。

入口仍为 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`。普攻沿既有目标/按住语义，1 三箭连射、2 点按穿透射击、3 箭雨，空格共用闪避。穿射不是新增长按蓄力。移动命令在当前未释放箭射出后中止后续连射；闪避、死亡、眩晕立即取消未发射部分；已释放箭保持独立生命期。未新建装备/伤害系统。保留 Rogue 兜帽、Fab 静态头像及独立展示蓝图的所有人工参数。

## 交付与实际改动

- B01 `01_flight_safety`：弓口防穿墙查询改用与飞行一致的 WorldStatic/WorldDynamic/Pawn 对象集合；不再依赖墙是否阻挡 Visibility。低帧率最后一帧按剩余寿命裁剪扫掠距离，不在寿命外继续命中。沿用整个运动区间扫掠、实体障碍终止和每箭每目标去重。
- B02 `02_release_alignment`：新增项目蒙太奇作者函数，在原包动作循环内重排起点，使拉弓先于离弦；不修改原包序列。普攻保留既有 .30 秒释放映射、1秒基础周期和 GAS 攻速归一化。三箭动作缩至1.2秒并同步释放间隔；穿射保持较长拉弓，调整释放到原包离弦窗口并提高飞速。音量与并发给出首版，未声称试听。函数包含只读实际动画图/段落描述，不凭 UpperBody 名称认定骨骼分层。
- B03 `03_release_presentation`：成功创建的箭统一触发弓口发射表现，移除技能胶囊中心旧入口，避免重复；生成/快照失败中断后续箭，不凭空播放射击。保留已提交成本/冷却，不添加失败退款。发射、碰撞日志包含箭身份/游戏时间，便于与连续帧关联。
- B04 `04_audit_and_docs`：只读技能/骨骼/箭轴/通知审计，以及本草稿。不会启动 UE、改属性或自动宣布通过。

## 离弦证据与节奏

B 本次实际查看了已有 `Saved/RogueReview/Final/frames/` 原包连续源帧。Fast/Med 在源0秒为满弦，0.05秒已释放；RMB_Fire 在0.05秒仍拉弦，0.10秒已释放。旧配置直接把Fast .20 / Med .30当源离弦，存在错位。这是旧真实渲染的本次复核，**不是当前战斗录像**；此前原型数据、骨骼与原包模型也不能证明现用兜帽模型已通过。

B02 Fast蒙太奇每段 `.4→.6→0→.4`，3轮，1.5倍率；暂按源1/30秒释放，逻辑时刻约 **.1556、.5556、.9556秒**，后摇至1.2秒。普攻循环从源.7333开始，原始释放映射至蒙太奇.30秒，不改变普攻攻速/周期公式。穿射保留 Drawback 1.8秒以3倍播放＝.6秒，Fire 2.4倍，暂按源.075秒离弦＝总.63125秒；飞速3200cm/s，连射2400cm/s。这些离弦点是20fps源帧之间的候选估计，须在当前 PIE 连续帧细调，不冒称精确测量。

作者脚本只覆盖上述明确参数；其顺序为现有C++默认→现有DA/蒙太奇→本批显式作者脚本。Primary/Fast蒙太奇混入.08秒、混出.12秒。连射技能不新接入AttackSpeed缩放（保持既有技能定时契约）；普攻仍使用已捕获攻速，装备/增益中途变化不让当前普攻周期突变。原ABP是idle/Jog_Fwd二元混合再接全身Slot，尚无真正的上半身分层或左右横移图；站定射击、动作结束恢复移动是这次实现边界。

## 箭与伤害/音效边界

继续使用原包实际 `SM_Sparrow_Arrow`，不以光点代替箭。BowEmitterSocket需在当前模型实际存在；缺配原逻辑会回退胶囊高度，审计必须把缺配列为失败而非接受。轴审计通过长轴与发射X轴平行只证明轴向，不能证明箭尖朝前；正负方向、骨骼自带表现箭是否与物理箭重复、近距离箭头、目标高度和薄墙需连续视觉确认。当前技能按鼠标平面方向和胶囊中心+15cm构造远端瞄点；高低地形/小体型目标尚无自动追踪补偿，不能宣称所有高度已经正确。

发射声与已结算命中声分离。DamageAudio Arrow + 当前表面、护盾/零伤害门控和音族节流仍走现有中央库；不按每个数值通道额外播放。B02发射增益连射.62/穿射.8，语音.50/.55，共享最多3声、40ms重触发/抢占淡出。已有 BattleSoundLibrary 释放素材与中央Arrow材质命中素材不重新导入、不移动。全局发射并发可能影响多施法者，待多人试听；nosound只允许证明引用/调用路径，不能证明音色或响度合理。

进攻快照仍在每箭实际发射时 CaptureOffense；技能等级/学派激活时捕获；飞行后换装不改变已释放箭，目标防御命中时读取。穿透一箭多目标不新增重复结算，命中声只由有效结算触发。没有任何二次伤害计算。

## A 的应用与验收

逐批读取READY、对比baseline SHA256、按hunk审查冲突，写REVIEW。B02新增反射函数，先保存关闭编辑器后完整构建；按 `.uproject` 的5.8关联引擎（LauncherInstalled.dat本次读取为UE_5.8/5.8.2）执行，不绕Live Coding锁。B没有启动任何UE进程或构建。B02脚本在完整编辑器执行，只保存 `/Game/Skills/Rogue`；不重跑整个角色作者流程。若当前蒙太奇被手调而不符合原一段布局，脚本会拒绝，交给A审阅。脚本中途失败不能标记配置成功。

`02_release_alignment/scripts/record_rogue_continuous.py` 在真实PIE中被动等待动作，记录6秒逐帧socket/手/箭位置及最多20fps视口图；不发技能、不修改冷却、不设置无敌、不重写目标属性、不退出编辑器。启动后走正常输入；单张截图、日志或粒子已激活不能替代连续画面。A须记录冷却配置，按自然冷却等待；不要复用旧 smoke_sparrow_character.py 中 IgnoreCooldowns=1 旁路。

| 验收场景 | 要求 |
| --- | --- |
| 150/1000cm近远靶、移动靶 | 弓口离弦同步；箭尖前向；命中按实际飞行；移动目标能真实躲开非追踪箭 |
| 10/20/60 FPS与单帧卡顿 | 每施放至多三箭，释放不漂离动作；寿命/范围裁剪后无越界伤害；不以低帧率假造补帧 |
| 2cm薄墙、WorldDynamic墙、Visibility Ignore墙 | 弓口与飞行扫掠均终止；墙后无伤害；图像中的箭不从墙后出现 |
| 两敌同线/重叠碰撞体/穿透 | 单箭每目标最多一次，继续同一条轨迹；后方墙可靠阻挡 |
| 点按/按住/连续重按/自然冷却 | 不改变既有语义；无第四箭、残留队列或额外激活 |
| 发射前后移动、闪避、死亡、控制 | 未发射部分按现有取消规则；已提交箭独立存活；无中断后凭空发箭 |
| 普攻攻速0.5/1/2、飞行中换装 | 使用正常装备/增益；普攻视觉释放与逻辑一致；既有OffenseSnapshot测试重跑 |
| 金属/肉体、盾全吸收/零伤害 | 中央反馈门控不变；实际有声设备试听另记，不把nosound判为通过 |

## 参考、验证状态与回退

已网上查到 [Diablo 官方 Rogue Trailer](https://www.youtube.com/watch?v=nqGKjAfMNYE) 与 [Blizzard 官方实机预告新闻素材页](https://blizzard.gamespress.com/en-GB/Diablo-IV-BlizzConline-Press-Kit)。本次仅检索确认入口，没有播放该视频，因此不报告暗黑4逐帧时长；设计采用“短三拍/长拉弓/直线贯穿”的需求方向，不复制游戏数值或专有资源。没有下载商业游戏素材。原包本地引用路径与SHA256在B02 sources.json；第三方许可沿现有Fab/包来源记录。

B已验证：相关当前代码/作者脚本、旧原包多时刻渲染实际目视、引擎本地头文件API、交付Python语法、精确差异和原始/结果SHA256。B01已看到A的applied_pending_build REVIEW。B未验证：任何本次C++构建、当前资产实际读取、UE/PIE、连续游戏动作、正向箭尖、音频试听、多人/Cook及矩阵全部结果。A应在最终正式文档追加本次真实结果和失败项，不把本文直接改称全部完成。

代码回退仅反向应用所属hunk并先检查后续修改；不得reset/clean。资产回退通过匹配UE恢复configuration.json记录的原属性/蒙太奇结构及混合值；不通过文件系统直接替换引用中的uasset。新并发资产可留为未使用，不删除用户文件。动态头像、装备预览和静态Fab头像均不在回退范围。

## A的夜间整合记录

B01–B04已逐批核对当前磁盘SHA并应用，完整构建和资源配置已执行；详细真实结果见[NightAcceptance_2026-11-30](NightAcceptance_2026-11-30.md)。审计确认Rogue兜帽模型，静态Fab头像与两套Studio没有保存修改。最初DA箭轴为0旋转；A通过UE导出原网格并检查几何，确认尖端为局部-Z，三个DA设置ArrowMeshRotation.Pitch=90、ProjectileMeshScale=(.55,.55,.55)。后续轴平行审计全部true；B的tip_sign_verified字段仍保留false，因为其算法仅检查包围盒，尖端证据单独记录在A_Dungeon/arrow_geometry.png和ArrowAxis/configuration.json。

实际地牢已运行连射、穿射、箭雨及普通攻击，连续帧与Launch/Collision时间戳保留；不能将其扩大为上表所有近远距离、薄墙、极低帧率、取消和多人场景均已通过。所有运行nosound，发射声配置及中央Arrow反馈路由不等于人工听感验收。资产回退先恢复配置值/蒙太奇结构并经UE保存，不直接复制备份二进制回正式目录。

## 2026-11-30 收弓基础动作闭环（接管后的新版）

用户已授权本聊天直接整合及运行 UE。此节覆盖上文旧 idle/Jog_Fwd 和旧普通攻击时序；连射、穿透继续保留现状，待基础动作视觉验收后再接。

正式入口仍为 `/Game/Characters/Rogue/Maps/L_SparrowPrototype` → PIE → 背包装备“游侠练习弓” → 左键地面移动、左键敌人攻击、再次左键地面取消并移动。基础攻击沿用既有点按/持续自动攻击语义，没有另加长按蓄力。

`BP_Sparrow` 改用 `ABP_RogueBowDown`，底层为原包 `Travel_Mode_Idle_BowDown` 与 `Sprint_Fwd`，按实际水平速度调整步频。此处“收弓”指手持弓放低，不是背到背后或隐藏武器。已通过当前兜帽模型实际渲染检查源姿态。

动作阶段为收弓待机／收弓移动 → 停步举弓 → 离弦 → 放低弓 → 恢复移动。实现是基础移动混合加完整身体蒙太奇，`EUmbraBowPose` 暴露当前表现阶段；不是声称已搭建 AnimGraph 状态机节点，也不把名为 UpperBody 的全身 Slot 当作骨骼分层。站定射击由既有控制器/GAS 负责，伤害仍由物理箭命中后的既有 GAS 链结算。

项目派生序列 `A_BasicBowDown60` 将已读原包放低弓、RMB_Drawback、Primary_Fire_Med 的实际骨骼轨道编排成 1.1 秒动作：0–.15 举弓过渡，.15–.40 拉弦，.40–.433 衔接释放片段，约 .4667 离弦，.7667–1.1 放低弓。动画根位移固定，避免覆盖游戏移动。生成器同步源采样和压缩采样率；首次旧素材副本的 29 fps 不兼容导致编辑器退出，已修正并重新生成保存。

配置来源与覆盖顺序：C++ 默认 → 蓝图/能力默认 → 显式 `Scripts/configure_rogue_bow_down.py`。基础周期 1.1 秒、windup=.4667/1.1、VisualStrike=.4667、取消混出 .22 秒；普攻既有攻速快照仍控制整体播放速率。动画 `SourceRunSpeed=450cm/s` 仅校准步频。新文件不修改原 Paragon 包、Fab 静态头像或两个 Studio 的人工参数。

录制工具 `Scripts/smoke_rogue_bow_down.py` 通过 EnhancedInput 注入完整左键的 PrimaryAction 与 PrimaryAttackAction，使用真实导航/敌人/装备流程；PIE 将 IgnoreCooldowns 设为 0，没有无敌/伤害/攻速覆盖。仅本次 PIE 镜头距离改为 650cm 便于观察，不保存镜头资产。原始帧、每帧姿态/速度/socket/物理箭与判定保存在 `Saved/RogueBowDown/Gameplay/evidence.json`。无声音运行，不代表试听完成。

回退：在 UE 中将 BP_Sparrow AnimClass 恢复为 ABP_Sparrow；GA_SparrowBasicAttack 的原值见 `Saved/RogueBowDown/configuration.json`（周期1、windup .3、取消混出 .15、AM_Primary）。恢复旧蒙太奇列表及对应 VisualStrike override 时同时参考先前配置，不重置其他能力参数。新资源可留为未使用，不直接替换/删除 uasset。新增源码与测试辅助函数仅按所属差异撤回并完整构建，保留其他聊天修改。

绿色异常修复：箭的发射调用中央 MulticastSkillPresentation 后，原判断 `bTargetedDirection && Execution != Projectile` 将 RapidFire/PenetratingShot/ArrowRain 也当作方向范围技能，生成了带贴花及独立伤害 Tick 的 UmbraDirectionalSkillEffect。现在明确排除 IsBowSkill()，仍保留正常发射声音/粒子分支，命中只由箭处理。此处修复的是错误路由，不通过把角色材质染回原色掩盖问题。专项 PIE 脚本每帧检查没有该范围 actor，同时记录目标生命和箭出现时间。完整构建已通过；当前实际复录结果以随后验证记录为准。

当前验证（2026-11-30 16:29）：UE 5.8.2 完整 Development 构建成功；资源由编辑器保存，新资产 LFS filter 已核实。最终真实 PIE 179 帧、约8.9秒，全部抓帧成功；正常地面点击移动、站定射击产生箭、离弦前取消无新箭、离弦后移动均通过。每帧断言无 UmbraDirectionalSkillEffect，通过；逐时刻画面复核确认先前角色/木桶绿色投影消失。日志记录两箭分别碰撞目标。目标 Health 保持1000，本次未记录 Shield，故碰撞证据不能扩大为伤害数值验收。未试听（nosound）、未验证多人/Cook、低帧率矩阵、各攻速档、薄墙与连射/穿透新动作。急转身披风摆幅仍偏大，视觉效果尚待用户验收，不称最终动作品质完成。脚本原始结果保留 recorded_pending_visual_review；本段及 ReviewSheet.png 记录后续人工多帧复核，未篡改原始证据。日志存在引擎启动 UnifiedErrorTest 附近 Condition failed 输出，未将全日志宣称零错误；本次 Python 验证无异常、进程正常退出。

### 披风摆幅修正（2026-11-30 16:35）

通过 UE 实际读取，L_SparrowPrototype 无 WindDirectionalSource；原 Rogue 组件 ClothVelocityScale=1、ClothMaxDistanceScale=1、TeleportRotationThreshold=0。普通攻击开始时既有 BeginPrimaryAttackFacing 会直接调整朝向，原设置没有突转布料保护。只降低惯性到 .25 的第一轮仍见披风高甩，因此最终在 BP_Sparrow Mesh 设置：ClothVelocityScale=.25、ClothMaxDistanceScale=.35、TeleportRotationThreshold=60度、ResetAfterTeleport=true。保留布料模拟与自然跑动后摆，限制相对动画姿态的模拟位移；大角度单帧突转重置布料。没有修改 Paragon 原包网格/布料配置，也没有修改 Studio。

作者入口 Scripts/configure_rogue_cloth.py：编辑器保存 BP 后运行相同真实输入 PIE。最终182帧约8.9秒，移动、射击、离弦前取消、离弦后移动四项再次通过，未产生错误范围技能 actor；已查看连续时刻帧，站定射击时披风不再出现之前明显向上翻卷，移动仍有后摆。证据 Saved/RogueBowDown/RogueClothFixed.gif、ReviewSheet.png、ClothCapture.log、cloth_configuration.json；调整前录像 BeforeCloth.gif。此次是资产参数修改，没有新增 C++ 或重新构建。未验证其他地图风场、极低帧率、长时碰撞穿插和多人；不宣称所有布料场景彻底无穿插。回退只需在 UE 将上述四项恢复为 cloth_configuration.json 的 before 值并保存 BP；不替换二进制文件。

录像时基更正：此前 GIF 编码逐帧传入约49ms，Pillow按GIF厘秒精度截成40ms，导致约8.92秒源片段实际播放7.89秒（约快13%）。已改用累计时间边界量化，重新读取编码确认182帧总8.92秒；正确入口为 Saved/RogueBowDown/RogueClothRealtime.gif。之前 BeforeCloth.gif/RogueClothFixed.gif 不用于判断实时速度。实际移动样本最高500cm/s（项目原有值），动画参考450cm/s意味着满速1.111倍；录制镜头650cm为观察动作临时拉近。此次只修正媒体编码，没有改游戏移速或动作资产。

## 2026-11-30 跑动与脚步校准

上文450cm/s为历史配置，已由源动画支撑脚轨迹和真实PIE验证修正为775cm/s；低速采用180cm/s阈值的连续姿态混合。补齐中央音频库Sparrow专用脚步行，保留最终落脚检测。实现、参数覆盖、证据及限制见 [RogueLocomotion](RogueLocomotion.md)。

## 2026-12-01 官方 ABP 接入

先前接线为 `ABP_SparrowOfficial`，其视觉效果已被用户否决。最新接线为从官方完整基线逐项适配的 `ABP_SparrowLocomotion`，详见 [RogueOfficialBaseline](RogueOfficialBaseline.md)。普攻仍为 `AM_BasicBowOfficial`，未在本轮继续拼接；上文及旧版 [RogueOfficialAnimation](RogueOfficialAnimation.md) 仅保留历史，旧回退参数不要用于撤销最新批次。
