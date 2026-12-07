# 毒云持续形态预览（2026-12-01）

用户批准先做预览、审核修正后再绑定。素材仍来自 BuffLoop；原资产不变。

## 预览资产与入口

- `/Game/Combat/Elements/Review/Poison/NS_PoisonCloud_Review`：原毒雾的独立副本。
- 同目录 `BP_PoisonCloud_ReviewEnemy`：旧近战敌人蓝图的独立预览副本。
- `Scripts/preview_bounded_poison_cloud.py`：只保存上述副本，临时 PIE 展示，5/30 秒各一张图；不保存地图或正式敌人。
- `ConfigurePoisonCloudReview` 只接受 Review/Poison 路径，明确覆盖注入 Density/Temperature Mult=0.6、活动求解器三个 DissipationRate=6。原 TunePoisonStatusVolume 保持原参数。

## 当前实现边界

这是显示效果和消散平衡预览，不是已经完成的网格密度硬钳制。预览控制器用 smoothstep 在0.8秒内将组件缩放增长到(0.75,0.75,0.65)、User._AllAlpha增长到0.55，之后保持。中毒刷新不重启增长；结束演示中0.4秒淡出后移除标签。该淡出时序用于视觉审核，尚未接入正式状态结束回调，不代表正式伤害状态被延长。

显示参数限制不能保证流体内部密度严格不超过某个值。内部采用减少注入并加速消散的方案；若审核要求严格密度/空间软边界，需要后续在项目独立求解模块加入对应限制并重新测试，不能把组件缩放当作模拟密度上限。

## 验证

UmbraEditor Win64 Development 完整构建通过（Saved/PoisonReviewBuild.log）。副本 Niagara 编译 Valid=1 Ready=1。首轮因 EditDefaultsOnly 禁止改运行时实例而停止，已改为独立预览蓝图。最终 PIE 与截图以 Saved/PoisonStatus/BoundedReview 为准，待测试完成记录。未更改正式绑定；未验证多人、多敌人性能或打包。


### 首版结果与待办

10项生命周期检查通过，40秒墙钟时间对应37.66秒模拟时间，刷新复用且移除清理；两张截图显示烟雾几乎不可见，视觉审核不通过。额外一次预览因Python未暴露deferred spawn接口而停止，已改为在未保存的编辑器关卡放置预览敌人再进入PIE。

修正版源码将注入提高至1.8、消散回调至4。当前其他任务SixRarity的两个编辑器进程仍占用模块，无法完整构建；修正版尚未构建、尚未写入资产、尚未验证。不得把现有已保存0.6/6副本当作完成版。首版证据为Saved/PoisonStatus/BoundedReview/pie.json。


### 恢复后实测（21:11）

修正版1.8/4构建检查成功、Niagara Valid=1 Ready=1，已保存到独立副本。动态缩放版本仍不可见，不能继续判定只是浓度过低；固定网格缩放为1并回到世界原点附近后恢复显示（两因素同时改变，具体原因未隔离）。当前脚本仅增长透明度，不再动态增长网格尺寸。

最新PIE约39.95秒模拟时间，10项生命周期检查通过并自动退出。5/30秒两张图显示烟团仍偏厚，后期轮廓更高；尚未达到严格的增长上限，不应批准正式绑定。下一步需要真正的空间范围和密度限制，不能以缩放/透明度上限冒充流体上限。实际照片已交用户审核。移动跟随及严格上限尚未验证。


## 角色中心上限修订（21:27，当前预览）

用户最终要求以角色中心定位，测试敌人使用现有骑士和骷髅。入口 `Scripts/preview_center_bounded_poison.py`；独立蓝图 BP_PoisonCenter_Knight / BP_PoisonCenter_Skeleton，正式蓝图未保存修改。

实际实现：复制引擎 DissipateFloat 到项目 Review/Poison/NMS_PoisonDensityBound，只将密度节点切换到副本，将其既有 Clamp 的 Max 从1e9改为0.35。温度仍走原模块。限制在该密度消散输出阶段生效，不声称其他中间阶段也经过逐体素读回验证。原 NiagaraFluids 模块不修改。硬模拟域 User.WorldSpaceSize=(200,200,160)cm，SourceOffset=(0,0,0)，预览敌人 EffectOffset=(0,0,0)。这是矩形模拟域，不是先前计划的椭球软遮罩；软边缘目前依赖源形状与消散，未实现独立椭球遮罩。

第一轮发现原 User._height=80 仍使源靠近上边界，造成截断平环，未通过视觉检查。最终预览控制器在创建组件后设置 User._height=0、User._Size=0.45；保持组件缩放1，User._AllAlpha在0.8秒内渐入到0.55。这三个参数由预览脚本控制，尚未接入正式运行时，也尚未全部写成系统默认值。注入1.8、消散4、浮力0。

验证：UmbraEditor完整构建通过，副本Valid=1 Ready=1；骑士与骷髅各32秒模拟测试通过，刷新复用同一组件、移除销毁。每种5/30秒各一张图（Saved/PoisonStatus/CenterBoundReview），检查烟团留在躯干中部，没有上升烟柱或首轮平环。未验证移动跟随、精英缩放、多人、多敌人性能、60秒以上稳定性、逐体素GPU读回。日志存在既有Zero attributes警告。外观仍偏浓，交用户审核后决定调整和正式绑定。


## 稀薄版审核（21:43，当前）

用户接受位置和大小，要求降低浓度。位置、域尺寸和发射尺寸保留。密度Clamp降至0.12，但单独修改未带来明显外观改变；关闭ParticleSourceEmitter实体绘制也未单独解决。最终关键是体积火焰材质的温度不透明度与温度颜色通道：从Niagara属性绑定中移除DensityGain/FireOpacityGain/TemperatureGain，改为渲染器固定标量0.02/0.02/0.002。只作用于项目预览副本。仅降低FireOpacityGain时出现过亮绿光，加入TemperatureGain后消除。不能再把此前过浓单纯归因于密度或实体注入粒子。

最终构建通过，骑士和骷髅各32秒PIE的刷新复用及结束清理通过；各留一张30秒图，人工检查可看到身体轮廓、没有过亮光团。证据Saved/PoisonStatus/CenterThinReview/result.json及Knight_30.png/Skeleton_30.png。每轮仍为限帧稀疏截图；本轮进行了多次调参验证。正式敌人未绑定，移动跟随、多人和打包未测。等待用户审核当前稀薄程度。


## 中等浓度审核（21:47，当前）

用户认为稀薄版太淡。只将FireOpacityGain从0.02调至0.06，TemperatureGain从0.002调至0.006，保持比例避免重新出现过亮绿光；DensityGain=0.02、密度Clamp=0.12、位置/模拟域/发射范围均保留。构建通过，骑士和骷髅各32秒PIE刷新复用及清理通过，各仅一张30秒图。证据Saved/PoisonStatus/CenterMediumReview；正式绑定未改，等待审核。移动/多人/打包仍未测。


## 2026-12-01 22:22 用户收紧范围：忠于原素材，只修积累

本节取代以上外观调参方向。用户不要求重新设计毒雾；停止使用自制材质、温度颜色覆盖、密度钳制等预览方案。历史资产保留但不再作为接入候选，正式敌人绑定未改。

`preview_center_bounded_poison.py` 已改为直接引用 `/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison`，不再调用 ConfigurePoisonCloudReview、不复制修改材质、不覆盖 _Size/_height/_AllAlpha。测试蓝图仍在 Review/Poison，偏移为角色中心。注意该源资产已有历史积累修正（注入3、活动求解器消散3等），并非供应商未经修改原件；不得称为完全恢复供应商原版。

本轮骑士、骷髅各32秒标签PIE通过：持续期间单组件，非零标签刷新复用，移除后销毁；每种只留一张30秒图。证据 Saved/PoisonStatus/SourceFaithfulReview/result.json。人工检查两图仍为很浓的体积团，不能据此宣称视觉积累问题已解决，也不能从单帧判断是否持续增长。源资产SHA256仍为6DBB7EDD1A141EE70BE208F9B3278A587320B3CDEFD707660A708445A53BF43B。

当前证据排除了本测试中的重复组件生成，但尚未确定供应商原件长期循环时的注入/粒子生命周期问题。下一步须与可验证原件对照，仅修累积来源，保留原材质与配色。未验证真实技能连续刷新、移动、多敌人及打包。本轮仅Python脚本变更，语法检查通过，未新增C++构建。


## 2026-12-01 用户截图指定回退：CenterBoundReview（当前唯一目标）

用户停止继续优化，明确要求回到所附图阶段。逐像素BGRA SHA256验证附件与 `Saved/PoisonStatus/CenterBoundReview/Knight_30.png` 完全相同：EF9050C65C185409518CB73DD628D9A20B44C91998307B14568AE50735521F51。此决定取代以上原版还原、SourceMax、寿命修复等试验方向，不继续自动调参。

恢复为新独立资产 `NS_PoisonCenterApproved`，从未被本轮改动的生产素材复制，使用独立 `NMS_PoisonCenterDensityBound`，避免后续自制材质与0.12密度上限污染。ConfigurePoisonCloudReview恢复当时配方：密度消散输出Clamp Max=0.35，模拟域200/200/160，SourceOffset=0，TunePoisonVolume review分支（历史注入参数1.8、活动求解器三入口4、浮力0）；原材质绑定与源粒子渲染器保持原状态。这里记录的是历史配置恢复，并不把可能受动态输入覆盖的注入参数宣称为已测有效值。

预览脚本保持角色中心EffectOffset=0、User._height=0、User._Size=0.45、组件缩放1、User._AllAlpha在0.8秒内渐入至0.55。骑士/骷髅预览蓝图重新引用恢复版，正式敌人蓝图及生产素材不变。脚本不再调用后续源Max实验、自制材质或颜色修正，旧试验资产仅留档、不删除。

之前本轮的原备份持续播放和SourceMax单独测试已完成，但不能宣称修复了积累；用户随后明确终止该方向。相关证据留在VendorBaselineReview/SourceMaxReview/SourceLifetimeReview，均不作为当前候选。

恢复验证：UmbraEditor Win64 Development构建成功（Saved/PoisonCenterRestoreBuild.log）。Python语法检查通过；PIE结果待写入下节，不沿用历史测试冒充本次结果。


### 回退复测完成（22:39）

Niagara编译Valid=1 Ready=1。骑士、骷髅各32秒PIE通过：单组件、15秒非零标签刷新复用、32秒移除清理；各只留一张30秒图（Saved/PoisonStatus/ApprovedCenterRestored）。已人工核对恢复后的骑士与用户选择图，颜色、中心位置、范围和浓厚形态一致，动态模拟不承诺新截图逐像素一致。两种敌人截图均已查看。测试编辑器自动退出。未测真实技能连续施毒、移动、多人、长时间性能、打包；不扩展为正式绑定验证。此版锁定，后续外观改动需用户新指令。

## 2026-12-02 正式接入遗漏修复
用户报告实机仍累积。核查发现此前批准的恢复版只在预览脚本中完整配置：正式运行时只使用通用EffectOffset/EffectScale，没有_height/_Size/_AllAlpha和0.8秒渐入；configure_enemy_status_presentation.py仍指向旧生产毒雾。编辑器读回旧BP_Enemy_Melee_01和BP_Enemy_ARPGDarkKnight确实为Vfx_GpuVolumetricPoison。审计按父类到子类顺序保存，后续子类读回可能已继承本轮父类修改，不能用其previous_system推断修改前独立覆盖。证据Saved/PoisonStatus/ProductionBinding/before.json。
新增可配置PoisonedEffectParameters和PoisonedFadeIn，在激活前写入批准的参数；非空参数表使用胶囊中心/相对缩放1，0.8秒smoothstep渐入后关闭组件Tick。已有中毒标签刷新不重新创建组件或重启渐入；移除/死亡销毁。六个原生产入口已通过Unreal保存NS_PoisonCenterApproved及0/0.45/0.55配置，原审核材质、求解器和源资产不改。同步旧总配置脚本防止重跑恢复错误引用。
六个蓝图的Frozen/Burning/Poisoned Duration实际读回均为3秒，本次保持。手动入口及技能周期覆盖见[ElementalStatusTuning.md](ElementalStatusTuning.md)。完整构建通过，正式长时间PIE结果另记，不把单组件检查当作逐体素密度证明。


正式回归完成：骑士/骷髅普通各60秒、精英各8秒真实技能每秒施毒，始终复用同一Niagara组件；四种敌人均通过中心位置、自然到期销毁、再次施加和死亡清理。Saved/PoisonStatus/ProductionBinding/smoke.json为passed，日志PoisonProductionSmoke.log；全程无截图。原BuffLoop源资产SHA256仍为6DBB7EDD1A141EE70BE208F9B3278A587320B3CDEFD707660A708445A53BF43B。未做本轮视觉帧对比、GPU密度读回、移动或多人验证；本轮确定修复的是正式绑定/参数遗漏和验证生命周期，外观沿用先前审核版。

