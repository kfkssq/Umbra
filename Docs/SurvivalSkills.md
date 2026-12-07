# 治疗药水与闪烁冲刺

2026-11-29 表现修订；2026-11-28 初版规则保留。实现范围：R药水、地面药水补充、怪物死亡掉落、普通空格冲刺及火系表现。验证状态见文末和 Progress.md；不能将实现说明视为测试结果。

## 配置入口与覆盖顺序

2026-11-30 临时调试覆盖：按用户要求，`DA_BlinkDash` 与 `DA_GreystoneEvade` 的 `CooldownSeconds` 均设为 **0秒**，作用于两个角色；下表5秒为原设计值。当前动作执行中的重入、攻击/眩晕/冻结/死亡和地面门控保持原规则。`Scripts/configure_dash_cooldown_preview.py` 可重施此覆盖，加 `-RestoreDashCooldown` 恢复5秒。旧初始化脚本会恢复设计值，重跑后需再应用临时覆盖。C++定义校验仅为BlinkDash允许有限非负冷却，零值不创建冷却效果；其他技能的正冷却校验和全局冷却开关不变。

| 内容 | 权威入口 | 默认值及单位 |
|---|---|---|
| 药水容量、治疗比例、自然补充 | BP_UmbraPlayerState → SurvivalComponent；C++默认 → Blueprint默认 | 4瓶、35%最大生命、30游戏秒/瓶 |
| 药水当前次数 | PlayerState生存组件，服务器修改、仅向拥有者复制 | 初始满瓶；不进入背包 |
| 冲刺距离、时长、冷却 | /Game/Skills/Survival/DA_BlinkDash；C++默认 → 数据资产 | 500cm、0.32秒、5秒 |
| 冲刺距离进度 | DA_BlinkDash.DashProgressCurve → C_EvadeProgress | 归一化时间/距离；17点单调曲线，快起步、缓收尾 |
| 冲刺动画与脚步 | BP_UmbraPlayerState.SurvivalComponent | AM_Evade，起步SW_EvadeBrush，落地footstep_02 |
| 尘土/治疗微粒 | 生存组件选择BP_EvadeDust/BP_DrinkMotes/BP_PickupMotes；BP覆盖原生默认 | 本地短生命周期材质Billboard，颜色/数量/尺寸cm/时长秒由BP配置 |
| 两项技能及顺序 | BP_UmbraPlayerState.InitialSkillSlots | 第7格药水、第8格冲刺；保留前六格 |
| 输入 | /Game/Input/IMC_Default、IA_HealingPotion/IA_BlinkDash、角色AbilityInputActions | R、SpaceBar；SpaceBar替换模板跳跃绑定 |
| 地面药水 | /Game/Skills/Survival/BP_HealthPotionPickup | 130cm三维拾取距离、120秒存在时间、落地前0.4秒不拾取 |
| 死亡掉落 | 敌人PotionPickupClass/PotionDropChance；C++ → 敌人BP → 场景实例 | BP_Enemy_Melee_01配置15%；独立于装备掉落抽取 |
| 火系附加表现 | BP_UmbraPlayerState.SurvivalComponent | NS_Dash_Fire/NS_Blink_Fire，FireEffectScale=0.42；无学派和非火学派使用普通动作/尘土 |

药水采用[暗黑4 2.5对应的官方说明](https://news.blizzard.com/en-us/article/24244465/vanquish-the-lesser-evils-in-season-of-divine-intervention)：基础4瓶、瞬时35%最大生命、每30秒补充1瓶。不是早期持续治疗版本。地面模型、光效、掉落概率及距离是Umbra初版调参，不宣称逐像素或逐参数复刻。

## 药水规则

UUmbraSurvivalAbility负责GAS输入，UUmbraSurvivalComponent持有次数。喝药复用UUmbraSkillHealEffect和ASC.ScaleActiveHealing，应用既有治疗加成，并由属性集钳制生命上限。满血、零瓶、死亡、无有效角色或实际未产生治疗时不消耗。喝药不占用攻击状态，也没有独立攻击动画锁；菜单和既有选点状态仍服从角色输入门控。

次数在应用GE前预留，并阻止同步回调重入；治疗失败返还。第一次缺瓶开启自然补充计时，重复喝药不重置该计时；补满时停止，死亡期间不补瓶。复活不额外重置次数，不增加存档系统。

地面药水通过服务器短周期近距离检查拾取，阻挡物会阻止隔墙拾取。满瓶时留在原地，站在药水旁喝掉一瓶后能在下次检查自动拾取。成功后才销毁拾取物，多个玩家不能重复取同一瓶。网络行为已实现，但多人验证单独列示，不能以单人PIE替代。

## 冲刺规则与饰品顺序

用户确认：取最先装备且仍在身上的第一件饰品，与它当前位于四个饰品槽中的哪一个无关；卸下后顺延，重新装备排到末尾。装备快照Items现有插入顺序保留装备时间顺序；MoveRelic只交换Slot、不重排Items，RemoveAll保留剩余顺序，因此无需新增存档或额外排序状态。

ReadFirstAccessorySchool是独立入口，不放开原六技能ReadSchool对饰品的限制。只读第一件真实Accessory；第一件无学派时返回无学派，不跳到后面的火系饰品。沿用SchoolRules对实例词条的归一化判定；装备门槛与学派来源仍分离。施放时保存是否火系，移动中换装不改变本次表现。

冲刺向当前移动方向，其次鼠标地面方向，最后角色朝向。方向先通过现有ASC可靠RPC送至服务器，服务器重新计算位移。胶囊路径扫掠截断墙体和其他阻挡碰撞；每25cm采样脚下静态地面，避免只验证终点而越过坑洞。移动不足30cm拒绝且不进入冷却。CharacterMovement的Root Motion持续执行碰撞扫掠，结束速度清零。现阶段保留角色碰撞，不提供穿敌、穿墙、无敌或解控。

冷却来自真实GAS效果，不受原型IgnoreCooldowns开关影响，不应用尚未设计的冲刺急速缩减。死亡/眩晕/冻结会结束当前冲刺并清理状态与特效；不隐藏角色、不改材质、不改碰撞响应，因此无需依赖额外恢复脚本。火系不产生伤害，不添加燃烧地面或元素异常。两项能力不消耗技能点升级。

## 表现与资产

保留供应商原资产；火系使用 /Game/Asset/BlinkAndDashVFX/VFX_Niagara 下的NS_Dash_Fire、NS_Blink_Fire。已通过编辑器读取：两者使用精灵和特效静态几何，没有公开的骨骼网格参数。仅起步播放Blink，缩放0.42，取消结束爆闪。移动期间附着角色根胶囊，避免角色网格旋转和脚底偏移影响方向。停止后允许粒子尾迹自行结束，并设最长存活时间兜底清理。

实际保存的技能栏原有6格；ConfigureWarriorSkillBar现在保留现有格子，并补入第7、8格。R格显示实际药水次数，空格格显示真实冲刺冷却。配置脚本只重建本功能两个按键映射，空格替换原跳跃。

药水改为项目自建扁圆瓶、瓶颈、金属箍和软木塞，深红高光瓶体、暗边和低强度红光；材质为不透明玻璃外观近似，没有折射或真实液面。0.4秒短抛落，成功拾取后0.14秒收缩。喝药与拾取分别使用上升红色微粒与短促微粒，避免大范围红灯。五种新材质显式连接UE5.8 Substrate Front Material，不能只连接旧式BaseColor/Emissive。

普通冲刺使用Manny的MM_Dash重定向到Greystone，项目内保存IK Rig/Retargeter、AS_Greystone_Evade和AM_Evade。全身DefaultSlot单次播放，.035秒混入/.07秒混出；动画禁用根运动、锁根，位移只由CharacterMovement的MoveToDynamicForce与进度曲线控制，避免动画叠加位移。起步、每.075秒及结束产生短尘土。0.32秒是Umbra调参，不是测量所得暗黑参数。

HUD药水保留已有金色瓶形图标，冲刺改用已有movement_b靴子图标；用药/补瓶与冲刺冷却完成有.3秒轻脉冲，零瓶数值变红。声音拆成项目程序合成SW_Drink、SW_Pickup、SW_EvadeBrush，加已有落脚声；火系起步播放一次短点火声 SW_FireDash_Ignite（2026-11-30 替换原 approaching whoosh）。没有提取暗黑音画资源。音源配方和哈希见[SurvivalPolishAudio](SurvivalPolishAudio.md)。

视觉参考：[暗黑4药水实物图](https://mythicdrop.com/guide/diablo-4-healing-potions)、[Xarrio普通闪避录像](https://www.youtube.com/watch?v=gLQdCzrUjkw&t=81s)。参考瓶体轮廓、红色辨识、动作与轻尘土；录像中的职业/装备强化效果不作为普通冲刺默认。当前是接近参考方向的第一轮表现，非逐像素复刻。

## 验证入口

- Scripts/audit_survival_skills.py：编辑器只读盘点原始槽位与输入。
- Scripts/configure_survival_skills.py：显式资产初始化，保存前备份至Saved/SurvivalSkills/Backup。日常调参直接修改资产；重跑会覆盖本功能配置。
- Umbra.Skills.Survival.Definitions：保存资产、输入标签、配置及无攻击Montage契约。
- Scripts/smoke_survival_skills.py：真实Enhanced Input、治疗、满血/容量门控、地面药水原地补充、补瓶计时、装备顺序、冲刺与冷却的渲染PIE验收。
- Scripts/visual_survival_dash.py：仅将PIE世界慢放到0.1倍，逐帧读取实际游戏视口；不改保存的冲刺时长、距离或Niagara资产。
- Scripts/configure_survival_polish.py：在初版基础上创建本轮资产；末尾调用finalize_survival_polish.py修正Substrate输出和HUD预览。重跑覆盖本功能表现参数。不要单独重跑旧初始化脚本覆盖新表现。
- Scripts/render_finalize_survival_polish.py：实际渲染编辑器中完成最终材质编译保存并运行画面检查；不要用NullRHI配置结果代替渲染验证。finalize脚本重建本功能材质图，修改配方后可重跑。
- Scripts/visual_survival_polish.py：普通/火系分别截取5帧，验证5米位移、全身动画、尘土与元素选择、结束清理及药水治疗/拾取。
- Scripts/smoke_survival_skills.py加-SurvivalPolish：原有行为回归输出至Saved/SurvivalPolish/Behavior，保留旧轮证据。
- Saved/SurvivalSkills：本机审计、配置与PIE输出，不提交生成数据。

待后续扩展：Boss药水阈值及血条节点、治疗井、其他元素专属表现、元素伤害机制。初版不新增完整Boss/存档/消耗品背包系统。

## 2026-11-28 初版验证（历史记录）

- UE5.8.2完整UmbraEditor Win64 Development构建成功，最终日志Saved/SurvivalBuild7.log；资产由匹配编辑器创建、保存并重新读盘，新增6份二进制资产均匹配Git LFS规则。
- Umbra.Skills自动化13/13通过（0失败、0带警告测试），包含新增Survival.Definitions及原有12项技能回归；报告Saved/SurvivalSkills/Automation/index.json，日志Saved/SurvivalAutomation.log。启动日志仍有项目/第三方既有警告，并非整个编辑器日志零警告。
- 渲染单人PIE行为通过49项（Saved/SurvivalPIE7.log、Saved/SurvivalSkills/PIE/result.json）：正式输入绑定、怪物死亡独立掉药、初始4瓶、35%GAS治疗、满血/零瓶/容量门控、站立原地拾取、正式30秒自然补瓶、饰品顺序与换槽/卸下/重装/无学派首件、火系Niagara组件激活、约500.28cm位移、5秒冷却门控、四面墙体拒绝且不消耗冷却、中断后位移0cm、粒子清理、死亡禁止喝药。
- 已查看药水地面模型和8格HUD截图。早期脚本的按键释放发生在同一输入帧，首次编译卡顿会导致漏按；已要求跨游戏帧释放后再按。最初撞墙恢复测试受场景铁砧影响，最终使用临时开阔地夹具验证。PIE7的fire-dash截图误抓编辑器视口，不作为火焰视觉证据；后续独立慢放使用明确的PIE视口读取。
- 独立火系慢放通过，记录0.035/0.07/0.12/0.17/0.3/0.7游戏秒6帧，已人工查看起步、飞行中和收尾截图，确认火焰、火星、烟雾与起终点闪烁实际呈现。证据Saved/SurvivalVisual.log和Saved/SurvivalSkills/Visual；慢放仅用于观察，原速移动与清理由上面的PIE验收覆盖。
- 未验证多人联机、打包、人工音频试听、完整Umbra.*、复杂坡地/悬崖地图及隔墙拾取专项。测试运行带-nosound，不能把声音资产引用有效当成听感验证。地面瓶和图标仍属原型表现，非暗黑逐像素复刻。未提交或推送。

## 2026-11-29 表现修订验证

- UE5.8.2 UmbraEditor Win64 Development完整构建通过，最终增量日志Saved/SurvivalPolishBuild3.log；反射/布局变更在关闭编辑器后编译，没有用Live Coding代替。
- Umbra.Skills自动化13/13通过，0失败、0带警告测试。包含归一化进度曲线、非循环全身蒙太奇、动画禁用根运动、独立喝药/拾取声音契约；报告Saved/SurvivalPolish/Automation/index.json。
- 最终规则渲染单人PIE通过49项：Saved/SurvivalPolish/Behavior/result.json及SurvivalPolishBehavior.log；治疗、满血/空瓶/补瓶、30秒计时、敌人掉落、饰品先后、墙体、冷却、中断和死亡门控。位移500cm，中断后位移0cm。
- 音源三份SHA-256与记录一致，功能目录25份uasset/WAV均匹配LFS；配置、最终材质、读盘、画面与行为脚本AST语法检查及相关已跟踪文本git diff --check通过。
- 初次渲染检查发现材质灰色/微粒未显示，故早期Visual/Visual2不作为美术通过依据。修复Substrate输出、透明混合并使用带渲染编辑器编译保存；最终视觉结果另见Progress本轮记录。
- 最终保存运行SurvivalPolishVisual7.log及独立重新加载SurvivalPolishVisual8.log：普通/火系各5帧，34项检查通过，均移动500cm；已查看红色瓶体、治疗微粒、普通尘土、火系移动与8格HUD截图。最终证据Saved/SurvivalPolish/Visual/result.json及同目录PNG。独立加载只读材质，不临时重编译或修复资产。
- 未验证多人、打包、完整Umbra.*、复杂坡地/悬崖、人工音频试听与性能。声音配方是初版合成音，不宣称暗黑原音或听感复刻；药瓶仍是不透明玻璃外观近似，HUD使用现有素材。没有提交/推送。
