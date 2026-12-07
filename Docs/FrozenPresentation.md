# 冻结表现与毒火爆发（夜间原型）

原批次以已经应用Batch01的当前磁盘制作补丁，C仅写交付目录。A已应用、完整构建、用UE保存资源并执行真实伤害PIE；最终结果和未覆盖范围统一见[NightAcceptance_2026-11-30](NightAcceptance_2026-11-30.md)，不能把下面的完整覆盖矩阵理解为全部通过。

## A的渲染兼容修正

五份材质连接Substrate Unlit BSDF的Front Material，Alpha同时调制Emissive和Transmittance；原Legacy Emissive/Opacity作者配方已更新。霜壳/冰晶启用SkeletalMesh、Clothing、MorphTargets使用标记；三个MI_NightFrozen实例提供俯视亮度，Tint分别为Frost(2.4,3.6,4.25)、Crystal(1.2,2.48,3.28)、Mist(.64,.9,1.02)。材质EmissiveGain默认Burst=40、Ring=12、其余=1；实例覆盖优先于父材质默认，运行时Tint/Opacity曲线仍由视觉Actor驱动。所有数值只影响表现。

首次创建执行configure_elemental_presentation.py；已有父材质需要这次兼容迁移时，以`REBUILD_NIGHT_ELEMENT_MATERIALS=True`的执行globals显式重建五份图，再执行`Scripts/tune_night_elements.py`。强制模式会覆盖这些项目材质图，已手调后不要盲重跑；Before_*保留写入前副本。普通模式仍保留已存在图。材质setter的本机UE5.8实现写入后固定返回false，因此用参数读回和保存结果验证，不对该返回值断言。

## 冻结
不改变任何 Cold 触发条件、耐受门槛、持续 GE、动画/移动恢复或控制规则。Statuses 监听已有 Frozen 状态；客户端本地生成单个 BP_FrozenPresentation，重复刷新复用，状态结束淡出 .32 秒，死亡/EndPlay 立即销毁。进场 .18 秒。参数位于该视觉 BP CDO，优先于原生默认；不影响 GAS Duration。

每个可见 SkeletalMeshComponent 产生独立 leader-pose 霜壳，材质噪声产生不均匀霜斑，Fresnel 产生薄冰边缘，法线方向仅推开 .45cm 防止深度冲突；保留原身体全部材质槽和 Overlay。模块化护甲只复制可见部件，避免隐藏主网格重叠。直属骨骼的静态武器有独立薄霜副本，不修改原武器。六处局部小冰晶使用现有 SM_IceShard_06，按网格最长边归一到 22cm，优先 spine_03/upperarm_l/r/calf_l/r/pelvis，非人形缺失骨骼使用身体局部坐标后备。贴地五片带深度淡出、噪声和软边的冷雾，持续缓慢移动，无新增伤害。

霜壳通过 UE BindClothToLeaderPoseComponent 共享原布料姿态，销毁时 Unbind(...true)。进一步核对本机 5.8.2 的 SkeletalMeshComponent.cpp：当前实现只切换 follower 的 bDisableClothSimulation/bBindClothToLeaderComponent，没有写 leader 模拟空间；头文件仍保留“强制 leader 本地模拟”的历史警告。因此以本机实现为准，不把旧注释当已发生副作用；带布料模型仍需实际验证跟随、结束和无跳变。脸部 morph、运行中换装、非标准骨骼、多人和大量同时冻结尚未验证。原始受击/选中 Overlay 没有写入；验收需观察冰壳是否把闪光遮得过重。

## 毒火读图
BP_PoisonFirePresentation 为 .65 秒非碰撞、不复制、无伤害的表现 Actor，由权威状态组件 multicast 触发。绿色薄雾在约 .13 秒变橙，14片受限范围喷散迅速淡出；地面细环在 .16 秒内扩至实际 220cm 原型半径，之后消失。单片软边/噪声/深度淡出，最大喷散位置限制在半径内，不铺整屏。实际伤害仍由 Batch01 的球内成员快照与原 GAS 结算。

环 Plane 为100cm，scale=Radius/50；材质环UV半径=.49，显示边缘较伤害半径内缩2%，这是保守画面边界。伤害查询是三维 actor-center 球，环是地面投影，不宣称垂直距离等同圆柱。默认不穿墙裁剪表现、不做地表模拟。新增世界表现没有声音，已结算 MagicBurst 沿中央库去重/限频，需实际试听。

## 资源配置
关闭编辑器完整构建后打开同版本 UE，执行：

```python
exec(open(r'C:/Users/kfkssq/Documents/Unreal Projects/Umbra/Scripts/configure_elemental_presentation.py', encoding='utf-8-sig').read())
```

脚本创建 /Game/Combat/Elements 下5份项目原创材质和 BP_FrozenPresentation、BP_PoisonFirePresentation；保留已经存在的材质图与 BP 美术参数，重跑仅补齐缺失项并重绑三个敌人 BP 的两个新 class 字段。现有毒雾、原 FrozenEffect/BurningEffect、时长/移动/伤害、Rogue 外观及两套 Studio 参数不改。备份/保存 hashes/配置报告在 Saved/NightRun_2026-11-30/C_Elements/IntegrationEvidence。脚本配置通过不等于看过画面。

来源：冰晶复用 /Game/Asset/__AoeVFX/_GenericSource/FBX/SM_IceShard_06；本批 sources.json 记录当前文件SHA256，原购买/下载授权及原包 hash 见 Docs/AoeBarbarianSources.json、Docs/AoeBarbarianImport.md。现有包未发现独立许可文件，本轮无下载、复制或重分发原资源；不编造 CC0 授权。材质图为本项目原创；Plane 是随 UE 发行的 Engine BasicShapes；不引入新第三方来源。网格内容、朝向、透明排序仍待编辑器确认。

## 分层验收
1. A 核对 baseline 后应用；因为新增反射 class/属性，关闭 UE 完整构建；检查 Output Log、UHT/编译错误。
2. 执行配置脚本并重新读盘，确认三个敌人 CDO class 路径；git check-attr filter 检查新增 uasset 为 lfs，不直接编辑二进制。
3. 开始正常带渲染 PIE，可执行 smoke_frozen_presentation.py 做独立标签生命周期回归（明确不是伤害验收）；依次对机器人、男/女模块化 Dark Knight 指定 ELEMENTAL_TEST_ENEMY，检查单 actor、刷新复用、动画标志恢复、原始材质槽不变、淡出清理。该脚本不关冷却、不改AI或生命，不退出编辑器。
4. 正常战斗真实 Cold 命中破耐受才触发冻结，观察进入/持续/结束；重复冰伤刷新，移动停止→解冻恢复，死亡不恢复移动；检查选中/受击闪光、武器和布料、其他状态共存。主动运行 capture_elemental_acceptance.py 在已有 PIE 中旁观90秒，特效期间10fps连续PNG加时间戳，不生成任何状态或伤害。用连续序列/录屏看完整动作，不能仅凭 actor存在或单图验收。
5. 用正常技能先毒再直接火触发，记录毒图标消失→绿色燃起→橙色爆发→范围内/外血量，逆序/全盾/周期火/致死直接命中不爆。必须开声音人工听；nosound只允许标配置与日志路由，不标试听。
6. 验收产物分开写：Automation结果、生命周期脚本结果、真实战斗序列、人眼画面意见、人工听感。A的真实战斗包含Cold剑气冻结、活敌自然解冻、Poison剑气后Fire环绕剑和清理，证据在A_Dungeon/ElementsGameplay；人工听感未执行。标签夹具不替代上述流程，其他模型/刷新矩阵尚未全部运行。

## 回退
只由 A 在审查后对照 baseline 恢复两个组件源文件，移除新增类/脚本/文档前确认没有后续依赖。资产绑定在 UE 中恢复两个新 class 为原值（通常None），新增项目资源若需删除用编辑器并先检查引用。原有状态规则和供应商源资源无需回滚。不得删除或覆盖其他聊天的工作。
