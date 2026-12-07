当前冰霜已改用原地图整组剑身与原生完整拖尾，入口与验证见 [OrbitOriginalIce](OrbitOriginalIce.md)；下文旧冰霜改色副本记录仅作历史，不是当前选用效果。

> 火焰已改用 [素材地图原样预制件](OrbitOriginalFire.md)，优先于旧 Fire/Orbit 字段；其余五学派仍按下面的旧实现记录，待逐项重做。

> 2026-11-26 用户视觉验收未通过：现有五元素及原火焰改造版不能视为外观完成。暂停批量推进，先以原包火焰剑为基准，逐学派由用户验收。下文保留为旧实现技术记录；粒子数和生命周期通过不等于视觉还原通过。

# 环绕剑六元素特效

## 配置入口

`/Game/Skills/Greystone/DA_SwordStorm` → `Storm / Orbit / Schools` → `OrbitSchoolVisuals`。

- `Trail`：拖尾 Niagara；使用既有以角色为中心的轨迹采样和生命周期绑定。
- `Aura`：剑身 Niagara；使用 `User.Color`、`User.Color001`、`User.SwordLength`。
- `Overlay`：附加剑身材质，不替换实体剑原材质。
- `TrailMaterial`：拖尾材质。
- `Color`：初始值从 `/Game/UI/Skills/DA_SchoolBannerStyles` 的对应 `EmblemColor` 读取。是保存到技能的配置值，不会自动随旗帜后续修改；需要同步修改或显式重新执行配置脚本。
- `GlowIntensity / AuraIntensity`：剑身覆盖层/粒子亮度。

| 学派 | 剑身资源基础 | 项目资产前缀 |
|---|---|---|
| 雷电 | NS_Sword_Electric，电弧 | NS_OrbitSword_Lightning |
| 寒冰 | NS_Sword_Ice，冰晶/冷雾 | NS_OrbitSword_Cold |
| 圣光 | NS_Sword_Mystic，金白光粒 | NS_OrbitSword_Radiant |
| 毒素 | NS_Sword_Water，绿色流动粒子 | NS_OrbitSword_Poison |
| 暗影 | NS_Sword_Dark，暗雾 | NS_OrbitSword_Shadow |

这些均为现有 `/Game/Asset/SlashTrailElemental` 资源的项目派生资产，保存于 `/Game/Skills/Greystone/FX`，不改第三方原件或原有授权来源。拖尾复用已验证的环绕采样结构，各学派保存独立副本。火焰沿用原有 Orbit 字段，新增学派 map 项优先于旧字段；无配置的非火焰学派不显示元素特效，无学派保持纯物理。没有新增或借用火焰音效给其他学派。

## 运行时

`AUmbraOrbitSword.VisualSchool` 在施放时从真实伤害快照获取并复制给客户端。角色换装备不会改变已施放的元素外观。伤害、持续时间和命中间隔不变。所有剑身粒子采用附着局部空间；拖尾仍通过独立世界方向的角色中心采样。到期停止发射，按现有短尾迹清理。火焰循环声与火焰命中表现仍仅火焰学派开启。

`Scripts/configure_orbit_schools.py` 是显式初始化脚本，会设置五项引用/颜色/亮度并保存派生资产；手工调参后不要重复执行覆盖。`Scripts/smoke_orbit_schools.py` 通过真实装备学派施放进行七案例检查，只用瞬态装备，不保存测试装备。

## 验证

实际结果与截图保存在 `Saved/OrbitSchools`，最终验证记录见 Progress.md。多人复制是否实际跑过以记录为准，不以 replicated 声明代替验证。
