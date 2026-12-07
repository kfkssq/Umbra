# 毒素环绕剑：Water 原包的轻量配色版本

本轮按“不要大幅改动原材质”制作候选效果，视觉最终由用户验收。

## 资源和改动边界

以 SlashTrailElemental/Map/Overview 的 SkeletalMeshActor_12、NiagaraActor_3 为原型，保留 SK_Dual_Blade_Talon、完整 NS_Sword_Water 和 NS_SlashTrail_Water。项目副本在 `/Game/Skills/Greystone/FX/`：

- BP_OrbitSword_PoisonWater：保留素材地图组件设置与相对挂接。
- MI_OrbitSword_PoisonWater：复制 MI_Weapon_Water，只改已有 Color 参数，不编辑父材质图。
- NS_OrbitSword_PoisonWaterAura：完整水系剑身效果，只改 User.Color。
- NS_OrbitSword_PoisonWaterTrail：完整三个 GPU 发射器，只改 User.Color 和共用环绕空间/生命周期适配。

颜色将原 RGB 重排为 G、B、R，蓝水变为黄绿色毒液。峰值亮度、透明度和通道间强弱保持：剑身 `(0.888,1.758801,3)` → `(1.758801,3,0.888)`；剑身粒子 `(555,2555,5555)` → `(2555,5555,555)`；拖尾 `(1,14,24)` → `(14,24,1)`。未替换纹理、未改混合模式、折射、材质图、粒子发射率或寿命。第三方原件与原地图不保存修改。

拖尾沿用 [OrbitTrailFrame](OrbitTrailFrame.md) 的角色圆心 Local Space、剑尖外缘、原宽度100cm，以及持续发射适配。水滴仍保留原素材的自然运动。此版本表达液态毒液，没有另加毒烟或冒泡效果。

## 配置与验证

`Scripts/configure_poison_water_orbit.py` 在原包 Overview 中运行，保存项目副本及 DA_SwordStorm 的 Poison.SourceVisual/Trail/SourceRotation；SourceTrailCleanupDelay=3.2秒。原始资源颜色为配置来源，脚本显式给出通道重排后的值；该预制件分支绕过旧 Poison Aura/Overlay/运行时染色参数，伤害和音效不变。

`Scripts/audit_poison_water.py` 只读检查原系统及材质参数。配置脚本对素材包所有 uasset 做前后SHA256核对。`Scripts/smoke_poison_water_orbit.py` 复用剑尖/圆心/移动/快照/清理检查，并进行火焰回归。Water 的全部拖尾发射器为GPU，不把空CPU读回当作轨迹数值验证；连续外观需检查真实渲染截图。证据位于 Saved/OrbitPoisonWater；最终验证结果见 Progress.md。

2026-11-26 拖尾衔接修正：Ribbon使用当前帧位置且按帧生成几何采样点，解决刀光前端落后剑身的问题；装饰粒子生成率、寿命、材质保持既有值。最新覆盖规则与验证见 [OrbitTrailFrame](OrbitTrailFrame.md)。
