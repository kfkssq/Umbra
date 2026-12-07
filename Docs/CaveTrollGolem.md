# Cave Troll / Giant Golem 资源适配

## 2026-12-07 当前：前掌与跪姿斧头接地

当前默认地图使用 `Boss/FlatContact/ABP_CaveTrollFlatContact`，待机和行走支撑期对齐脚跟/前掌/脚趾；跪倒及跪姿保留原始重定向躯干和腿部来源，在上一版 FootContact 上仅调整右臂，使原装斧头前端接地，并衔接起身开头。手指、斧头大小与握持变换、六招、五转身和完整无伤害 AI 不变。活动路径以 `Scripts/CaveTrollPlayable.json` 为准；发布入口 `publish_cave_troll_flatcontact.py`。已保存回读与 PIE 关键帧检查，行为回归已通过；边界及验证见 [动画质量记录](CaveTrollAnimationQualityReview.md)。下方 Support、Playable、FootContact 描述保留为历史记录，不代表当前整套活动配置。

## 2026-12-07 历史复修入口

本节覆盖下方旧版姿态说明：索敌警戒改为 `A_Repair_IdleRestless`，并非挣脱铁链；跪下/保持/起身改用 `Boss/Support` 三段胸肩展开、石斧平放的专用动作。五段持斧攻击保留原腕轨道，通过连续肩肘修正处理接地。原装石斧、完整无伤害 AI、六招、五种转身与 F7 测试链不变。右脚穿地及复杂地形适配仍未处理。配置来源、验证与限制见 [本轮复修记录](CaveTrollAnimationQualityReview.md)。

## 当前修复版：2026-12-06 动作、武器与转身

2026-12-07 用户授权替换为巨魔原装 `SM_Stone_axe`，组件单位缩放、保留原形；默认角色 Mesh 2.5 倍下长轴约 5.07 m。作者示例只摆放武器，没有现成握持挂接；项目重新校准握柄与斧刃方向，使用原石斧四张贴图建立项目材质补齐空材质槽。`Boss/Repair/A_Repair_*` 从干净动作重建，通过有限腕部方向变化和原肘部平面内的手部抬升分担接地调整，避免旧棍棒的大幅单肩补偿。五段转身、攻击根运动、ABP_CaveTrollRepair 与完整无伤害 AI 保留，F7 测跪地。此轮验证详见修复记录，前轮通过结果不能替代本轮验收。

此节覆盖下方旧实战版的动作来源、武器尺寸和“平移唯一由 CharacterMovement 驱动”的描述。实现、配置覆盖顺序和最终验证记录见 [动作修复记录](CaveTrollAnimationQualityReview.md)。视觉效果仍交由用户实机评审，不能用行为测试代替审美/手感验收。

## 当前交付：无伤害的完整行为测试（2026-12-06）

本节覆盖下方实战伤害方案：用户要求先评审 Boss 行为，尚未认可伤害及玩家攻击交互。默认地图仍使用 `Boss_CaveTroll`，AI 保持启用，不改为固定动作轮播。保留发现/咆哮、追击、转向、六招筛选、前摇跟踪和锁定、收招、脱战返回、重新索敌。

`AUmbraTrollBoss.bBehaviorTestOnly=true`，C++ 默认 → BP 默认 → 地图实例覆盖；`configure_cave_troll_behavior_test.py` 显式写入 BP 和地图实例，完整 author 脚本也保留此值。此模式在出招伤害入口直接返回，统一伤害入口拒绝涉及该 Boss 的请求（包括状态和反伤），IncomingDamage 结算另行兜底；CanBeAttacked 返回 false，避免玩家点选 Boss 自动进入攻击流程。普通敌人的目标和伤害规则不变。保留实体阻挡和导航，用于走位评审。已有伤害/失衡数值只作为未启用的实验配置，不代表已批准战斗设计。

游戏视口获得焦点后按 **F7**，或对实例调用 `TriggerTestStanceBreak()`：中断当前攻击 → 跪下 → 保持 4 秒 → 起身 → 1 秒恢复 → 继续 AI。跪地/起身期间忽略重复触发，返回途中不触发。该入口不消耗生命，不依赖玩家攻击；没有完全倒地或处决。F7 仅在行为测试模式有效，保留 F8 的编辑器弹出控制功能。

测试入口：`Scripts/smoke_cave_troll_behavior.py` 在未保存的 PIE 世界隔离其他敌人，覆盖追击、六招、跪地链、恢复攻击、返回与再次索敌，同时断言双方生命不变；结果写入 `Saved/TrollGolemImport/Boss/behavior-pie.json`。旧 `smoke_cave_troll_boss.py` 是伤害模式专用测试，不适用于当前默认配置。当前模式不是正式战斗验收，多人、复杂地形、玩家伤害/控制交互与数值平衡尚未验收。

本次完整构建通过，默认地图 PIE 15 项检查全部通过，双方生命全程不变，六招均由 AI 选用。相关 StanceSettlement / EnemyPoise / EntryCompatibility 三项自动化通过。PIE 使用函数入口验证跪地链，尚未人工按 F7 或逐帧复查此版本混合效果。启动历史断言和 Greystone 动画除零警告仍存在，未修改无关玩家动画。

## 2026-12-06 六招 Boss 实战首版

用户授权六招、完整 AI 与跪地失衡，明确不实现可恢复完全倒地和处决。新派生 `/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss` 继承 `AUmbraTrollBoss`，放在默认地图 `/Game/Maps/L_Prototype` 的 `Boss_CaveTroll`，原预览位置 `(0,750)`；Actor 缩放 1、Mesh 缩放 2.5，胶囊半高 300 cm、半径 135 cm。旧预览 Actor 保留但关闭显示，评审地图、第三方源资产不变。地图修改前备份位于 `Saved/TrollGolemImport/Boss/L_Prototype_before_boss.umap`。

### 所有权与配置

- `AUmbraTrollBoss` 负责目标选择、转向、攻击时序、逐击去重、跪地、恢复、脱战与死亡；普通 `AAIController` 仅执行导航。普通敌人的 AI 不变。
- 伤害走 `UmbraDamage::Apply`，六招使用明确钝击通道和 GAS AttackPower；伤害音效传递 Blunt，最终音效仍由中央库和受击表面决定。
- `UmbraDamage` 在真实直接命中 Spec 写入 `Umbra.Damage.Direct`，独立于仅面向技能/附魔的 `Umbra.Status.Direct`。`UmbraAttributeSet` 在生命伤害结算后调用敌人的默认空回调 `ReceiveSettledDamage`。只有 Boss 重写，且只接受玩家来源的有效直接生命伤害；护盾吸收、闪避、持续伤害和反伤不积累失衡。
- C++ 默认 → `BP_CaveTrollBoss` 默认 → 地图实例。`Scripts/author_cave_troll_boss.py` 仅显式运行时写回动画、招式、握持及表现引用。数值通过继承的 DebugInitialAttributes 在出生时以 GE 写入 GAS；初始生命 4500、攻击 35、护甲 15、移动 190 cm/s，均为试玩值。
- BP 的 `Attacks` 数组包含动画、播放速率、多个源动画秒数窗口、距离、冷却、锁定朝向时刻、收招休息及伤害配置。`FacingLockTime` 默认 0.65 源秒；出手后不继续追踪转向。每个窗口分别去重，连击不同击可各命中一次；离开攻击状态立即关闭窗口。
- 平移由 CharacterMovement 唯一驱动。`Boss/Animations/A_Combat_*` 是清除根骨位移/旋转的 60 FPS 原地副本，保留其余身体动作；`ABP_CaveTrollCombat` 使用现有可编辑恢复/移动图与 DefaultSlot 动态蒙太奇，切换混合 0.18 s。Root Motion 未启用。

### 行为和失衡

待机 → 发现玩家/咆哮 → 接近/转向 → 选择六招 → 前摇跟踪 → 朝向锁定/命中 → 收招 → 重新判断。按范围、朝向、冷却筛选，优先较少使用的招式并排除紧邻重复。缺乏视线超过 6 s、玩家死亡或越过出生点 2600 cm 警戒范围时返回；回家后恢复生命、清空失衡、恢复防御并等待 2 s 再索敌。不会瞬移回家。

失衡累计阈值 350（实际直接生命伤害），6 s 无直接命中后每秒衰减 30。达到阈值立即中断攻击 → KneelStart → KneelLoop 保持 4 s → KneelEnd → 1 s 收招。起身完成后 5 s 内不再累计失衡；跪地进出及保持期间仍正常扣血但不能重复失衡。使用独立失衡值，不把普通敌人的额外生命层改成 Boss 韧性。没有腿部独立命中、处决增伤或玩家配对动作。

Boss 持有 SuperArmor，阻止普通敌人击退/击飞/倒地逻辑抢占专用失衡；FrozenDuration=0，寒冷伤害仍有效，燃烧和中毒沿用既有系统。死亡从站立或跪地选择对应死亡动画，停止命中与移动；这是终结表现，不是可恢复完全倒地功能。

### 动作校准与验证入口

`Scripts/author_cave_troll_boss_contact.py` 为选用的挥击、重踩、咆哮、待机和跪地进出生成独立右臂修正副本，使用 `CaveTrollGrip.json` 握持/接地参数及脚本中注明单位的快速转腕安全余量；下砸和跪地循环沿用此前校准。仅修改右上臂、前臂和手腕旋转，使用 240 Hz 包围盒采样检查平面接地；不是地形 IK，也不等同全网格穿插检查。

`Scripts/audit_cave_troll_boss_motion.py` 输出实际武器端点和右脚轨迹。命中窗口按轨迹对齐：横扫 1.55–1.98、下砸 1.75–2.12、重踩 1.64–1.80、双扫 1.55–1.92 / 2.65–3.02、转身砸 1.70–2.10、三连 1.65–2.05 / 3.05–3.40 / 4.70–5.10（均为源动画秒，运行时除以该招 PlayRate）。武器沿棒身七点扫球，重踩以右脚位置判定地面范围；均检查场景遮挡。

验证命令/脚本：`Umbra.Combat.TrollBoss.StanceSettlement`、`Umbra.Combat.EnemyPoise`、`Umbra.Damage.EntryCompatibility`，以及 `Scripts/smoke_cave_troll_boss.py`。证据输出 `Saved/TrollGolemImport/Boss/`；当前验证结果见本节后续更新。多人同步、打包、复杂地形、全部 85 段动画和正式数值平衡不在此次首版验收范围内。

默认地图导航原配置为 Dynamic / ForceRebuildOnLoad=true，实测编辑器构建后有路径，但 PIE 中路径和投影为空，AI 移动请求返回 Failed。`build_cave_troll_boss_navigation.py` 将该地图现有 Recast 导航设为 Static / ForceRebuildOnLoad=false，以项目现有 SupportedAgent 配置重建并保存；不修改导航体范围、场景几何或全项目代理配置。静态导航需要在以后修改地形/障碍布局后显式重建，移动障碍不会自动更新导航网格；角色仍使用真实碰撞。

## 2026-12-05 握持校准已应用

本节覆盖下方早期握持失败记录中的当前设置。保留 `hand_r` 刚性挂接，用实际待机姿态的 14 个右手指节位置，在手腕局部空间拟合原 Manny 到 Cave Troll 的相似变换，取代此前估计的 90 度旋转和 20 cm 握持点。武器仍为原包 `SMGiantClubHandR`，不修改第三方网格、骨架或源动画。

参数来源为 `Scripts/CaveTrollGrip.json`：Club 局部缩放 `2.9588437`，位移 `(0.171309,3.155497,10.111298)` cm，旋转 `(Pitch 23.211693,Yaw -10.513174,Roll -6.660203)`。这是武器组件相对手骨的变换；角色实例仍保持 2.5 倍。14 点拟合 RMS 为 4.263 cm，是骨骼地标拟合误差，不是所有手指与握柄表面接触精度的保证。指节动画本身未改；通过武器尺寸、位置和方向改善现有手型的握合。

新增两个独立副本：`Animations/Calibrated/A_CT_AttackSwingSmashDown01_Grip` 与 `A_CT_CriticalHitKneelLoop_Grip`。`author_cave_troll_contact.py` 保持原时长，重采样为 60 FPS，只改右上臂、前臂、手腕三根骨骼的旋转；其他骨骼由原动作重采样。低位持棒时向身体右侧避让，保留手臂内外可达范围，避免把武器抬入脸部。平地离地目标为 10 cm，下砸 1.942 s 附近另有宽度 0.12 s、峰值 16 cm 的平滑安全余量，处理快速转腕的帧间下探。这是特定动作的离线姿态校准，不是运行时地形 IK。

`apply_cave_troll_grip.py` 已同步预览 BP 与两张地图的七个实例；默认地图 `Review_CaveTroll_Golem` 仍在原位置播放待机，评审图的 Smash/Kneel 改用校准副本。实例位置、旋转、角色缩放及其他场景 Actor 变换保持不变。`fit_cave_troll_club.py` 现为新应用脚本的入口，不再恢复旧经验偏移。配置优先级是 BP 默认 → 场景实例覆盖；显式执行应用脚本会将两者写回 JSON 配置。动画更新的是手骨世界姿态，运行时没有额外逻辑重写 Club 局部变换。

保存后重载检查七个实例的位移、旋转、缩放与骨骼挂接一致。两段副本分别保留 5.333333 / 3.666667 s 时长；对其余 69 根骨骼各取九时刻与原动画比较，最大位置差小于 0.00001 cm，旋转点积大于 0.999999999999。按 240 Hz 采样武器局部包围盒经骨骼变换后的最低点，下砸最小 7.920 cm、跪地最小 9.999 cm，未低于模型平面 Z=0；这些数值不等于实际网格表面接触间隙，也不验证斜坡、台阶或墙体避让。

证据保存在 `Saved/TrollGolemImport/GripCalibration/`：`candidate.json`、`contact_authoring.json`、`applied.json`、`saved_verification.json` 及校准姿势截图。旧 BP/两张地图副本位于 `BeforeApply/`。根运动配置未改，其他动作尚未完成逐帧武器轨迹、衣物与手指穿插验收；无 Boss AI/GAS、命中或地形适应验证，无 C++ 构建。保留原 85 段重定向动画供对照，新增两个校准副本。

接地避让的作者参数也在同一 JSON 中：相对肩部向右外侧 65 cm、向前 55 cm，抬腕达到 35 cm 时完全混入避让目标。只在显式重烘焙两段副本时生效。跪地的右手因此改为身体右侧持棒，不再以持棒手贴地支撑。最终 UE PIE 完成九组姿态渲染，检查待机两侧、挥击、重踩、下砸蓄力/落点/恢复与跪地；不等同整段实战或全部动画逐帧验收。

## 2026-12-05 武器绑定复核：历史握持未通过

用户反馈武器绑定问题。`Scripts/audit_cave_troll_binding.py` 只读检查默认地图、评审地图、原包演示 BP、85 段目标动画，并在未保存的 PIE 场景生成原包待机、当前巨魔待机、零偏移对照、独立武器、下砸、跪地六张截图。报告及图片位于 `Saved/TrollGolemImport/BindingReview/`。脚本报告 passed 表示采集成功，不代表握持质量通过；本轮没有保存地图或 Blueprint。

- 挂接链为 `Club`（StaticMeshComponent）→ `Giant_Golem`（SkeletalMeshComponent）→ `hand_r`。源和目标 `find_socket('hand_r')` 都为空，使用实际手骨，没有同名自定义 Socket 冲突。不是武器蒙皮绑定；武器是静态网格刚性挂接。
- 默认地图与评审图七个实例使用同一组局部变换：Location `(-21.0484,4.1478,18.4326)` cm，Rotation `(Pitch 81.2518,Yaw 111.9513,Roll 116.0260)`，Scale `(1,1,1)`。原包 Club 是零位移、零旋转、单位缩放。
- 当前握柄没有与掌心/指节握合。原脚本按单个待机姿态估计手骨方向，再增加 90 度旋转及假定 20 cm 握持点补偿，这不足以校准目标手掌。零偏移对照也存在错位，不能将简单清零当成最终修复。
- 同样 Actor 缩放 2.5、待机 25% 时，`hand_r` 到 `middle_01_r` 世界距离：原 Manny 23.808 cm，Cave Troll 74.183 cm，约 3.12 倍；两者 Club 网格和组件缩放相同。这是手部比例不匹配的证据，不代表武器应直接按 3.12 倍放大。独立武器截图确认完整网格可渲染。
- 下砸 40% 与跪地循环 25% 的武器穿地复现；目前统一挂接不能满足这些接地姿态。需先建立可靠握持局部坐标，再处理手指握合与接地动作，不能靠旋转武器绕过逐招验证。
- 85 段动画均可读取、使用 Cave Troll Skeleton、与对应 UE4 源时长一致。九时刻根骨采样中，41 段至少一轴跨度超过 20 cm，当前源和目标均未启用 Root Motion。例如向前走 Y 跨度 119.605 cm、三连击 329.113 cm，预览 2.5 倍时对应约 2.99 m / 8.23 m 的模型相对 Actor 位移范围。这不是新增重定向损坏，但接入移动/碰撞前必须选择根运动提取或原地动画方案，并检查循环回跳。

本轮证实骨架引用、时长、挂接对象和实例一致性；未完成 85 段逐帧的脚底、关节、衣物、手指及武器轨迹验收，也未验证 AI/GAS、命中、导航或打包。当前无碰撞、无 AI 是此前预览设计，不能视为完整敌人能力。后续应废弃旧 `fit_cave_troll_club.py` 的经验性旋转补偿作为最终握持标准，以专用武器握持 Socket/局部变换、合适武器尺寸及指节姿态重新验收。

## 2026-12-05 默认地图检查入口

用户要求先放入现有默认地图。`/Game/Maps/L_Prototype` 新增单个 `Review_CaveTroll_Golem`，位于 `Testing/CaveTrollReview`，坐标 `(0,750,-0.5)` cm，缩放 2.5，Yaw 180，循环播放 `A_CT_Idle`。出生点 `(0,0,92)` 旁约 7.5 米处可查看；没有 AI、伤害或碰撞。选中此 Actor 可在 Details 调整缩放；其他场景 Actor 的变换、默认地图设置及原有资源参数不改。

放置脚本 `Scripts/place_cave_troll_default.py` 按标签幂等更新这一实例。修改前地图副本位于 `Saved/TrollGolemImport/L_Prototype_before_troll_20261205.umap`；验证报告 `default_map_placement.json`。这是对下文初次导入时“不写正式地图”范围的用户授权扩展。

UE 5.8.2 保存后重载及 PIE 通过：单个带标记的实例存在，玩家正常出生，两个时刻手骨数值变化，原有 Actor 变换保持不变。实际游戏视角截图为 `Saved/TrollGolemImport/DefaultMap_CaveTroll.png`；巨魔位于出生画面右侧，当前默认镜头会裁掉部分身体，向右走近观察。不改变相机配置；实例设置 AlwaysTickPoseAndRefreshBones，保证离开画面后待机仍更新。未验证战斗交互或修复之前记录的逐招穿插，无 C++ 构建。

## 范围与来源

用户于 2026-12-04 提供两个本地归档，要求导入并适配。当前适配目标为此前查看的 Art.Hiraeth Cave Troll；双头 Troll 保留为来源资产，不默认替换目标。不增加完整 Boss AI、阶段规则、数值或掉落系统。

| 归档 | SHA256 | 来源说明 | 目标目录 |
|---|---|---|---|
| `C:\baidunetdiskdownload\Giant Golem.rar` | `B84DEBA02A125C6449676A0E6E5C096A25B710218A0338B907C1D28BD4C0F814` | [RamsterZ Giant Golem](https://www.fab.com/listings/cef387d5-ef6c-4edd-bb5b-7c0148ad7d40) | `/Game/Asset/GiantGolem` |
| `C:\baidunetdiskdownload\Troll Collection 5.0.rar` | `6E7BD0E24338B6809A5E5DA006BFDABEF3BD5A4AF12CFCE9A8F24538278E3309` | [Art.Hiraeth Troll Collection](https://www.fab.com/listings/03c7c0c1-e28a-48fa-bc87-063a2e8e8d49) | `/Game/Asset/TrollCollection` |

归档由用户提供，未核验订单或具体授权档位；许可沿用原作者及取得渠道的实际条款。归档 SHA256 标识本次输入，不证明授权。实际集合包括 Cave Troll 和 Two headed Troll，没有 Cyclops。

## 作者流程

在 `Saved/TrollGolemImport/Stage` 按原始引用目录解包，使用关联 UE 5.8.2 加载，`Scripts/import_troll_golem.py` 负责编辑器内迁移与引用检查；临时项目先修复 redirector，再通过 AssetTools 迁入正式项目，禁止用文件系统重排引用资产。

`Scripts/retarget_cave_troll_golem.py` 从 GiantGolem 的 UE4 版本生成 Cave Troll 专用 IK Rig、Retargeter 和动画副本，保存到 `/Game/Enemies/CaveTroll`。源模型、材质和原始动画不作调参覆盖。编辑器实际读取并生成 85 段动画；UE4/UE5 不作为两套独立招式计算。

## 配置与使用入口

- 原包：`/Game/Asset/GiantGolem`（335 主体资产）、`/Game/Asset/TrollCollection`（207 主体资产）；Troll 原演示地图的外部 Actor/Object 由 UE 迁移到对应 `__ExternalActors__/Asset/TrollCollection` / `__ExternalObjects__` 目录。
- 派生：`/Game/Enemies/CaveTroll`（90 主体资产），包含 85 个 `Animations/A_CT_*`、2 个 IK Rig、1 个 Retargeter、1 个预览 Blueprint、1 张预览地图。
- 打开 `/Game/Enemies/CaveTroll/Review/L_CaveTrollGolemReview`，Play / Simulate 观察待机、行走、三连击、下砸、重踩和跪地循环。原尺寸 UE4 人形模型提供比例参照。
- `BP_CaveTrollGolemPreview` 是表现 Actor，派生副本复用原包无胡须演示 Blueprint，`Giant_Golem` 组件替换为 Cave Troll 和专用动画，`Club` 组件保留 `hand_r` 挂接，使用 `SMGiantClubHandR`。`fit_cave_troll_club.py` 校正手骨坐标差异，并绕握持原点转向以避开巨魔宽厚的腿部；配置写在派生 BP 的 `Club.RelativeRotation`，评审图实例同步此值，实际值见 `Saved/TrollGolemImport/club_fit.json`。不继承项目战斗敌人，不拥有 AI/GAS。
- 预览实例统一缩放 2.5，仅为评审尺寸，不是最终 Boss 平衡配置。模型参考包围盒高度约 266 cm，预览参考高度约 665 cm；动作中的实际站姿高度会变化。
- 原图、正式敌人、角色、HUD、伤害和游戏默认地图均不属于作者脚本写入范围。预览图使用 GameModeBase；`finalize_cave_troll_review.py` 只配置此图的灯光与 GameMode。

实际骨架的头骨名为 `head1`，通过 `Head` 链映射动作源的 `head`。其余身体、四肢、手指链显式映射；使用目标参考姿态自动对齐并烘焙独立动画。运行时无需每帧重定向。85 段生成动画时长与 UE4 源逐个一致，当前保持未启用 Root Motion 的状态；未来战斗位移需要明确 CharacterMovement 与动画的唯一驱动来源。

## 导入修复与验证

UE 5.8.2 隔离项目重定位时，原包 Control Rig 对绑定骨架的缓存报错导致移动中断。重载后续迁；使用 UE ConsolidateAssets 统一临时项目重复资产，ResavePackages/FixupRedirects 清理旧路径。另将 17 个演示 PoseAsset 遗留的 `/Game/Characters/Heroes/Mannequin` 软引用改为本包 Manny/Quinn。这些是导入引用修复，不调整原模型美术或源动作。

正式工程新进程重载检查：632 主体资产，无缺失项目包依赖，无残留 ObjectRedirector。85 段专用动画逐一核对目标骨架、时长及五个时刻的髋部采样数值有限性。渲染/PIE 报告保存于 `Saved/TrollGolemImport/validation.json`，原始骨架与动画报告为 `retarget.json`，来源哈希为 `archive_hashes.json`。LFS 属性覆盖新增 `.uasset`、`.umap`。

实际 PIE 世界另冻结并渲染待机、三连击、下砸、重踩、跪地五个不同姿势，检查 `hand_r` / `head1` 数值及实际图像；报告 `pie_render.json`，截图 `PIE_*.png`，脚本 `render_cave_troll_pie.py`。编辑器静止视口对部分攻击没有刷新，早期无 `PIE_` 前缀截图不作为对应攻击姿态验收依据。六个评审实例的持续动画播放另由 `validation.json` 验证。

当前是基础适配预览，不能称为整套成品动作验收。木棒默认握持已从朝向腿部调整为垂持，`Club.RelativeLocation` 与 `RelativeRotation` 共同控制它；下砸、跪地的手部接近地面，统一挂接仍会使木棒穿地，需按最终选用招式处理手腕姿态/武器姿态。没有为掩盖此问题临时隐藏武器。完整挥击轨迹、指节握合、脚底滑动与全部 85 段逐帧检查均未验收。

原包演示 Manny/Quinn PoseAsset 仍有源动画版本过期警告；上述软引用修复不等于重新生成作者演示修正姿态。Cave Troll 预览直接播放目标 AnimSequence，不使用这些 PoseAsset；作者演示动画蓝图的完整表现未验收。

未实施或验收：完整 Boss AI、伤害判定、抓取与玩家配对同步、阶段切换、导航、多人、打包、85 段逐帧美术精修。当前的棍棒挂接不是完整武器命中系统，抓取/咬住/投掷片段也不会自动控制玩家。无 C++ 修改，不需要以构建结果替代资源验证；未提交或推送。
