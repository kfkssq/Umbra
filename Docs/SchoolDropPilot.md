# 六元素正常掉落试点验收

2026-11-25。实现范围：预算组、现役掉落内容、实例分布与单人验证。正式平衡值仍未定。

## 配置与实际调用链

L_Prototype 敌人 → NativeAccessoriesV1/DA_Loot_Prototype → Category/TypeGroup/Template → GenerationProfile/Pool → 实例 → WorldItem → Inventory → Equipment/GAS → ReadSchool → 技能栏与施放快照。
大类权重保持武器32、防具48、遗物10、材料10；原类型组权重不变。火把及单手剑组内追加六元素模板，保留原模板及纯物理来源。
全部新增资产位于 `/Game/Items/SchoolPilot`。六把元素火把10～20；六把混合直剑12～18挥砍＋8～12元素，总和仍20～30。两者允许主、副手；新模式补正等级暂全None，P=1，K物/K魔=100仅作可用配置。主属性门槛H正常生效。未设计正式曲线。副手全局贡献首次未配置时设原型0.5。
防具池新增12个候选（六元素A与六元素抗性），每项权重0.34；其他词缀权重不变。A在T1为2%/4%/6%，T2为4%/8%/12%；抗性为2/4/6及4/8/12评分。无额外学派保底、不强制元素词条、不改变足额生成规则。
现有盾牌模板仍属Weapon分类、无Weapon点伤且标为不可装备；本轮没有将其冒充可装备的非武器盾牌。副手六元素可达性由新增可装备武器提供。真正Armor类别且无Weapon配置的副手对象走随机词缀规则；生产非武器盾牌内容仍为空。

## 显式预算组与迁移

School.A.Shared：T1参考0.06、T2参考0.12；School.Resistance.Shared：T1参考6、T2参考12；School.A.LegacyFire：T1参考0.3。四个防具槽共用相同预算，故不按槽拆组。组ID随FUmbraAffixIdentity复制到新实例；AffixTierId仍是内容档、SelectedTier仍是候选下标。
旧FireA实例以显式AffixId兼容映射读取LegacyFire组，不修改任何实例。旧References保留用于双算；正式预算模式缺组/缺档不回退旧表。按组＋内容档唯一定位，检查重复键、单位、正分母。存在合格A但无法解析时不错误回退到抗性。
固定测试：同组同档2%/4%/6%÷6%＝1/3、2/3、1。测试还覆盖缺组、缺档、重复、零分母、错误单位及旧身份映射。
改前保存的6000件完整实例：新增可解析0，两边有学派而翻转0，原学派丢失0；ExportText完整载荷逐件不变（包括GUID、词缀身份、候选与已掷值）。
改后同一批新实例双算：旧表缺参考而现在可解析1158件；两边均有结果但学派翻转1件。此数字不等于旧实例迁移影响；旧表仅有Fire参考，可能跳过其他元素候选仍返回Fire。

## 40%校准

试点来源为现役正常掉落表。固定6,000个表种子17001+i，实例种子31001+17i+j；分别取来源等级1和10，每级3,000次，用现有两个内容档作分层原型验收。不是1～10每级穷举，也不是按玩家实际游玩时长加权。改前和改后使用相同种子与等级序列。
分母为成功生成的手部和胸部防具，合计按实际抽中的件数加权。改前手724、胸719均无学派。初始候选权重0.45得到手48.90%、胸46.87%，下调至0.34。
|槽位|学派件数/成功件数|比例|距40%（百分点）|
|---|---:|---:|---:|
|Hands|293/724|40.47%|+0.47|
|Chest|284/719|39.50%|-0.50|
|合计|577/1443|39.99%|-0.01|

有限样本比例不代表理论概率恰好40%；本次手胸合计的简单二项抽样标准误差约1.29个百分点。样本用于原型校准，不证明长期所有来源的平衡。

|品质|手部 学派/总数|胸部 学派/总数|
|---|---:|---:|
|普通|45/236 (19.07%)|48/244 (19.67%)|
|魔法|45/138 (32.61%)|54/159 (33.96%)|
|稀有|41/74 (55.41%)|44/76 (57.89%)|
|史诗|129/215 (60.00%)|108/185 (58.38%)|
|传奇|33/61 (54.10%)|30/55 (54.55%)|
|独特|无样本|无样本|

## 六槽最终分布

同一双槽武器计入两个槽的可装备分布，不能将六行相加当作总掉落件数。副手分母包含现役不可装备盾牌模板，其无学派结果不冒充可用盾牌。抗性兜底率、平分率均以该槽成功生成数为分母。

|槽位|总数|火|雷|冷|光|毒|暗|无学派率|抗性兜底率|平分率|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|MainHand|1627|13|9|5|11|5|2|97.23%|0.00%|0.00%|
|OffHand|327|5|9|5|11|5|2|88.69%|0.00%|0.00%|
|Head|715|56|53|48|58|54|50|55.38%|22.10%|0.84%|
|Chest|719|42|43|52|47|57|43|60.50%|17.52%|0.83%|
|Hands|724|49|52|57|34|56|45|59.53%|17.54%|2.21%|
|Legs|724|49|64|56|49|46|51|56.49%|21.41%|1.10%|

生成失败：0。现役池保留目标去重、互斥与足额生成；不是关闭校验后统计。

## 六槽×六元素可达来源

每格为实际抽中模板（前缀省略）；完整包路径见 Saved/SchoolDrops/after.json 的 reachability。防具的对应候选为 `/Game/Items/SchoolPilot/DA_Affix_<Element>A` 与 `DA_Affix_<Element>Resistance`，经V2/DA_Pool_Armor供给四槽。武器前缀为SchoolPilot，防具前缀为GeneratedEquipment/V2/Items。

|槽位|火|雷|冷|光|毒|暗|
|---|---|---|---|---|---|---|
|MainHand|DA_Item_SwordFire|DA_Item_SwordLightning|DA_Item_SwordCold|DA_Item_SwordRadiant|DA_Item_SwordPoison|DA_Item_SwordShadow|
|OffHand|DA_Item_SwordFire|DA_Item_SwordLightning|DA_Item_SwordCold|DA_Item_SwordRadiant|DA_Item_SwordPoison|DA_Item_SwordShadow|
|Head|DA_Item_ER_EquipParamProtector_930000|DA_Item_ER_EquipParamProtector_250000|DA_Item_ER_EquipParamProtector_1700000|DA_Item_ER_EquipParamProtector_590000|DA_Item_ER_EquipParamProtector_60000|DA_Item_ER_EquipParamProtector_90000|
|Chest|DA_Item_ER_EquipParamProtector_171100|DA_Item_ER_EquipParamProtector_1720100|DA_Item_ER_EquipParamProtector_330100|DA_Item_ER_EquipParamProtector_1740100|DA_Item_ER_EquipParamProtector_1991100|DA_Item_ER_EquipParamProtector_171100|
|Hands|DA_Item_ER_EquipParamProtector_1710200|DA_Item_ER_EquipParamProtector_1760200|DA_Item_ER_EquipParamProtector_1020200|DA_Item_ER_EquipParamProtector_1720200|DA_Item_ER_EquipParamProtector_1700200|DA_Item_ER_EquipParamProtector_290200|
|Legs|DA_Item_ER_EquipParamProtector_80300|DA_Item_ER_EquipParamProtector_280300|DA_Item_ER_EquipParamProtector_180300|DA_Item_ER_EquipParamProtector_1810300|DA_Item_ER_EquipParamProtector_540300|DA_Item_ER_EquipParamProtector_80300|

## 改动清单与复跑

代码：Items/UmbraItemDefinition.h新增实例预算组；Equipment/UmbraSchoolRules.h/.cpp增加显式预算解析、旧身份映射、诊断及资产校验；Tests/UmbraSchoolDropTests.cpp新增预算与真实表抽样/迁移测试；Umbra.Build.cs增加Json报告依赖。
Items/UmbraItemTooltipData.cpp修复仍拒绝副手新模式武器的旧校验；EditorTools/UmbraSkillEditorLibrary.h与UmbraSchoolUIAuthoring.cpp增加只展示真实已装备实例的PIE接口，不生成或替换装备。
资产：SchoolPilot下12词缀、12武器Profile、12装备模板、1补正规则；修改V2防具池/生成Profile、现有FireA、SchoolRules原型、现役LootTable与PlayerState副手贡献。精确保存列表见Saved/SchoolDrops/assets.json。
脚本：configure_school_drops.py通过UE创建/保存资产，可用UMBRA_SCHOOL_WEIGHT调整试点候选权重；smoke_school_drops.py执行真实PIE；report_school_drops.py整理报告。首次迁移前必须先运行Umbra.Items.SchoolDropAudit留存before.json，不得用迁移后资产伪造基线。

## 验证与边界

自动化报告：5成功、0失败，详见Saved/SchoolDrops/AfterAutomation。完整UmbraEditor构建通过；Rider项目已刷新。引擎仍有既有工具链/弃用警告。
PIE：passed，正常敌人死亡128次，报告Saved/SchoolDrops/pie.json。错误（如有）：
现役技能实际生命差值：36.5556640625；临时配置的快照诊断生命差值：125.0。后者只证明现有框架，不等于正式技能变异已经制作。
在途快照保持：True；下次施放重读装备：True。

|实际正常掉落用例|模板|槽位|学派|穿脱不重掷|详情字体/颜色|
|---|---|---|---|---|---|
|none|/Game/Items/GeneratedEquipment/V2/Items/DA_Item_ER_EquipParamProtector_1770300.DA_Item_ER_EquipParamProtector_1770300|<UmbraEquipmentSlot.LEGS: 3>|None|True|True|
|resistance|/Game/Items/GeneratedEquipment/V2/Items/DA_Item_ER_EquipParamProtector_680000.DA_Item_ER_EquipParamProtector_680000|<UmbraEquipmentSlot.HEAD: 0>|<UmbraWeaponDamageType.FIRE: 3>|True|True|
|A|/Game/Items/GeneratedEquipment/V2/Items/DA_Item_ER_EquipParamProtector_600000.DA_Item_ER_EquipParamProtector_600000|<UmbraEquipmentSlot.HEAD: 0>|<UmbraWeaponDamageType.COLD: 5>|True|True|
|weapon|/Game/Items/SchoolPilot/DA_Item_Poison.DA_Item_Poison|<UmbraEquipmentSlot.MAIN_HAND: 8>|<UmbraWeaponDamageType.POISON: 7>|True|True|

|现役技能|执行方式|UseLevelDamage|附魔公式数|
|---|---|---|---:|
|/Game/Skills/Greystone/DA_BreachSlash.DA_BreachSlash|<UmbraSkillExecution.PROJECTILE: 5>|False|0|
|/Game/Skills/Greystone/DA_SwordStorm.DA_SwordStorm|<UmbraSkillExecution.SWORD_STORM: 1>|False|0|
|/Game/Skills/Greystone/DA_LeapSlam.DA_LeapSlam|<UmbraSkillExecution.LEAP_SLAM: 2>|False|0|
|/Game/Skills/Greystone/DA_Guard.DA_Guard|<UmbraSkillExecution.GUARD: 3>|False|0|
|/Game/Skills/Greystone/DA_StoneRecovery.DA_StoneRecovery|<UmbraSkillExecution.STONE_RECOVERY: 4>|False|0|
|/Game/Skills/Greystone/DA_BattleFocus.DA_BattleFocus|<UmbraSkillExecution.BATTLE_FOCUS: 6>|False|0|
PIE重复生成的是现役敌人的克隆，掉落表/权重/词缀未强制；为隔离角色等级门槛，通过真实经验接口将测试角色升到上限，测试散落半径设400，目标AI停止。不是原地图未经夹具处理的长期自然游玩统计。
现役技能逐组合应标注“装备可掉落／栏位可解析／技能变异待制作”；护盾/战意保留辅助定位，UI不强制染色或追加伤害。未保存任何临时技能验收数值。
待验证/未实施：多人、打包、硬件鼠标操作、长期掉落经济、1～10所有中间等级与等级10以上正式平衡、非武器盾牌生产内容、四技能×六元素完整专属VFX/机制。
未提交或推送；未改原品质数量规则，未加入传奇威能或加工系统。

## 等级分层补充

|来源等级|手部|胸部|合计|
|---|---:|---:|---:|
|1|149/359 (41.50%)|147/360 (40.83%)|296/719 (41.17%)|
|10|144/365 (39.45%)|137/359 (38.16%)|281/724 (38.81%)|
当前原型敌人在PIE回读为等级1，因此现役来源的直接参考是等级1分层；等级10是内容档边界扩展验证。