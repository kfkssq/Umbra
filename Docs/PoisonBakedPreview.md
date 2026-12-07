# 毒雾烘焙临时预览

2026-12-02，用户授权：从已认可毒雾制作烘焙候选，保留颜色与质感，测试九名敌人同时中毒；审核后才可正式替换，不连续截图。

## 范围与来源

- 源：`/Game/Combat/Elements/Review/Poison/NS_PoisonCenterApproved`，继承现有 BuffLoop 资源来源与许可。
- 运行参数：`User._height=0`、`User._Size=0.45`、`User._AllAlpha=0.55`。
- 候选资产独立放在 `/Game/Combat/Elements/Review/Poison/Baked/`。不保存任何正式敌人蓝图或地图。
- `Scripts/bake_poison_preview.py` 使用 UE 原生 SceneCapture/RenderTarget/Canvas 烘焙，64帧、每帧256方形、2048方形图集，保留线性浮点颜色与透明通道。仅运行一份原始流体；烘焙帧不是游戏视口连续截图。
- `Scripts/preview_baked_poison.py` 创建单层透明无光照材质。将场景颜色的预乘透明还原，播放帧插值，尾部8帧向开头8帧交叉淡化；每个实例错开相位。
- 当前仅固定镜头临时平面展示，尚非正式 Niagara 状态绑定；多角度、运动跟随、自然消失与正式状态生命周期需要后续接入验证。

## 验证约定

相同九个敌人、相同位置与镜头，依次无雾／原版九份／烘焙九份；预热后采集10秒帧时间与引擎CSV GPU数据。截图放在性能采样之外，每种有雾方案一张。最终结论须基于实际CSV与可见有效毒雾，不能把空白烘焙的耗时报告为优化效果。

## 完成的临时验证（2026-12-02 14:28）

Python静态语法检查通过，编辑器材质保存、EXR导入、PIE九人显示与CSV采样完成。没有C++变更，本轮没有执行或宣称新的C++构建。最终编辑器已正常退出。

最终资源为 `T_PoisonBakedCaptured` 与 `M_PoisonBaked`。从真实骑士中毒组件捕获，清空附近碰撞目标、固定目标，并让捕获相机跟随Actor中心。EXR像素审计确认透明通道有效、帧间差异非零，抽查0/8/32/63帧有效雾气边界均未触及256方形帧边缘；中心约(120–125,127–130)。原毒雾颜色、浓度、参数未修改。最初失败的 `T_PoisonBaked` 是未使用草稿，不是最终图集。

测试为5名普通骑士、4名普通骷髅，固定镜头，PIE实际视口1636×732，ScreenPercentage=100、VSync关闭、采样期间不设帧率上限。每阶段预热约10秒，采样约10秒。中毒标签用于隔离外观成本，不包含实际周期伤害负载。烘焙组检查通过：0个原流体组件、9张雾片；仅临时销毁PIE组件，正式蓝图引用没有变更。

| 模式 | GPUTime中位数 | FrameTime中位数 | FrameTime P95 |
| --- | ---: | ---: | ---: |
| 无毒雾 | 10.51ms | 24.96ms | 32.56ms |
| 原版九份 | 687.63ms | 697.90ms | 723.30ms |
| 最终烘焙九份 | 11.17ms | 26.39ms | 34.20ms |

证据：`Saved/PoisonBakeReview/gpu_summary.json`、`performance_baked_final.json`、`bake.json`，以及 `Saved/Profiling/CSV/Profile(20261202_142007).csv`、`Profile(20261202_142030).csv`、`Profile(20261202_142738).csv`。用 `Scripts/summarize_poison_benchmark.py` 显式指定三份文件复算。去除采样命令边界；正常组去首尾各10帧，低帧率原版组去首2/尾5帧，留下15帧。因此结果仅是本机编辑器短测，不能当成打包版本或长时间P95保证。原版与基线来自同一次运行；最终烘焙修正居中后单独补测相同镜头与配置，避免重复原版高负载。脚本回调DeltaTime被UE截断为125ms，不用于原版帧时间结论。

最终静态审核图：`Saved/PoisonBakeReview/original9.png`、`baked9.png`。没有连续截图；调试期间另有少量单次失败图，最终图已覆盖错误朝向和裁边版本。最终烘焙版色相接近原版，但单层平面更平、对躯干遮挡更少，等待用户审核。未验证近距离绕视角、移动跟随、正式Niagara状态包装、淡入/自然消失、多人或打包性能；不替换正式绑定。

调试记录：编辑器性能设置用反射原名；PNG导出器不支持浮点纹理，改为EXR。独立编辑器模拟曾输出空图，改为真实PIE状态组件并审计像素。PIE不能保存新资产，采用EXR导出后由编辑器正式导入Review目录。相机使用look-at、雾片法线使用make_rot_from_z，避免Rotator位置参数和正负方向误用。所有最终二进制通过UE生成，Git LFS属性验证通过。

## 用户批准后的正式接入（2026-12-02）

用户明确“可以接入”。正式资源复制到 `/Game/Combat/Elements/Poison/`，材质改为引用该目录的贴图，增加默认值1的Fade乘数；不重新着色或改变原烘焙动画。六个既有敌人BP保存新网格/材质引用，清空旧PoisonedEffect和参数表，保留冰5秒、火7.5秒、毒10秒以及全部伤害和反应配置。正式纹理/材质已检查Git LFS属性。

`UmbraEnemyBakedPoison.cpp`由状态组件管理唯一的StaticMeshComponent：胶囊中心附着、绝对缩放260厘米、法线跟随本地摄像机反方向、无碰撞/阴影/光追可见性。材质Phase错开0～56帧，Fade沿用0.8秒平滑渐入。刷新不重新创建或重置；状态解除、死亡、火毒消费和EndPlay清理。专用服务器不创建。此实现直接复用审核时的单层网格呈现，不增加Niagara模拟包装。

配置入口与覆盖顺序见 [ElementalStatusTuning](ElementalStatusTuning.md)。`configure_approved_poison.py`已转发到新配置脚本，`configure_enemy_status_presentation.py`也已更新，不再回写原流体引用。

正式验证：UmbraEditor Win64 Development完整构建成功；`Scripts/smoke_baked_poison.py`独立PIE无截图通过普通/精英骑士及骷髅四类的渐入、真实技能重复命中复用、移动跟随、自然到期、毒火引爆、死亡清理与Owner销毁流程。九名实际技能中毒敌人保持九个烘焙组件、零个旧毒雾Niagara。证据 `Saved/PoisonBakedBinding/binding.json`、`smoke.json` 与 `Saved/PoisonBakedSmoke.log`，正常退出。

本轮正式接入九人短测：`Saved/Profiling/CSV/Profile(20261202_152439).csv`、`Saved/PoisonBakedBinding/gpu.json`。去首尾各10帧后439帧，GPUTime中位9.3054ms/P95 11.2816ms，FrameTime中位21.2961ms/P95 26.3766ms；这是一轮独立PIE样本，不与早先样本作精确增量推断，也不代表打包帧率保证。未执行多人、拆屏、多摄像机或打包验证。

回归发现StatusDamageAndThermalRemoval旧用例假设3秒，却继承了后续火7.5/毒10秒默认值。仅在该测试MakeTarget中显式设三种Duration为3秒，保留原伤害断言与正式默认。重新构建成功，`Saved/PoisonBakedRegressionFinal.log`记录PoisonFireLifecycle、PoisonFireReaction、StatusDamageAndThermalRemoval三项全部Success，退出码0。启动时的UnifiedErrorTest/Condition failed日志在改动前的预览日志中已存在，不将其误报为本次PIE状态检查失败。
