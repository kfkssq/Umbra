# HallowedDepths 线性战斗演示地图

> 2026-12-02：本文自建地牢样本已按用户要求退役并清理，以下入口与验证结果仅为历史记录；请勿按旧脚本重建。来源素材包保留，清理清单见 [ProjectCleanup](ProjectCleanup.md)。

2026-11-30：用户取消探索式关卡设计，改为单一路线、末端Boss房；优先复用作者完成场景。本轮地图入口 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo`。

## 场景来源与改动

以 CombatLab 为模板创建独立副本，前段保留作者墓穴走廊、门洞与牢室的连续组合。末端接一组源牢室副本，整体沿X平移-2800cm；两侧墙面连同附近装饰和灯光向外各移800cm，建筑构件不新增缩放。沿用原地板覆盖，保留原灯光与材质覆盖，端部使用作者完整封闭墙门组合补齐。

路线：出生点(1700,0) → 走廊(500,0) → 原牢室(-1900,0) → 连接(-3400,0) → 扩宽末端房(-4900,0)。单位cm。保留原图建筑细节，取消岔路、探索和回程捷径设计；地图默认入口配置不变。

源CombatLab既有剖顶、曝光和门洞碰撞处理随副本继承；这些是地图实例设置，详见 [HallowedDepthsGameplay](HallowedDepthsGameplay.md)。原包与CombatLab均不写回。旧五个模块样板与旧DungeonSkeleton不修改。

## 工具与当前边界

- `Scripts/configure_hallowed_linear.py`：创建新副本，整组复制源牢室结构与陈设，记录每个Actor的源引用与位移；拒绝覆盖已有地图。
- `Scripts/preview_hallowed_linear.py`：真实离屏PIE，从出生点连续导航至末端房并横向检查战斗空间；不使用传送代替通行，保存截图及射线采样。
- `Scripts/audit_hallowed_linear.py`、`Scripts/refine_hallowed_linear.py`：首轮定位并打开原末端的两层封墙实例，原网格不改。
- `Scripts/light_hallowed_linear.py`：末端房中央增设三盏1700cm衰减半径、无投影阴影的柔和补光；扩宽壁龛下补36块原规格地板，隐藏副本室外天空球，避免剖顶后露出天空背景。成功后拒绝重复应用。初始10cd在实机检查中偏暗，后续 `Scripts/tune_hallowed_linear_light.py` 将这三盏灯实例覆盖为100cd，未修改原壁灯。
- 证据：`Saved/HallowedLinear/`，包括源文件哈希基线、创建记录与实机结果。

地图仅有路线标记，已移除副本原有四名测试敌人，尚未接入最终Boss机制与奖励流程；不能将Boss房标记视为已完成Boss战。无C++修改，未进行新构建。场景观感待用户验收后进入战斗接入阶段。

## 验证

第二轮真实UE5.8.2离屏PIE通过（`Preview2.log`、`preview-second.json`，103.656秒）：从原出生点连续走完16段路线，包括原走廊/牢室、拼接入口与末端房两侧；32条角色头部/躯干镜头射线未命中遮挡。检查了入口、原牢室、扩宽房间的实际截图，发现中央偏暗及壁龛底部露空，因此补光和补地面后进行末轮检查。

补地面后的第三轮同样通过（`Preview3.log`、`preview.json`）：16段路线完成、32条镜头采样无遮挡。随后仅提高补光强度，使用 `-LinearVisualOnly` 模式定点传送拍摄三处正式镜头与末端房整体；该模式输出 `visual.json`，不作为连续导航验证。整体截图临时拉远至1800cm，正式玩法保持900cm。

最终补光定点检查通过（`VisualFinal.log`、`visual.json`，41.031秒），三处镜头采样无遮挡；已查看最终 `visual_02.png` 和 `boss_overview.png`，角色与地面可辨，牢房底部露空消除。最终图片为真实1600×1000渲染，不是概念图。整体风格仍待用户验收。

`source-verification.json`确认658个原包文件与CombatLab地图共659个文件哈希未变；新地图命中Git LFS。未验证敌人追击、技能战斗、Boss、奖励、音效、多人、Cook和性能。原包材质非虚拟纹理兼容错误、链条物理警告与VSM灯光重叠警告仍保留，不宣称日志无错误。第一轮拼接处无导航路径已修复，`preview-first.json`保留失败证据。
