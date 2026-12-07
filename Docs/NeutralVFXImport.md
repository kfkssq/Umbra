# 护盾与增益素材导入（2026-11-26）

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

## 2026-11-27 FANVFX 学派护盾（当前方案）

用户选择此前使用的 FANVFXCollection2 包。无元素学派仅保留缩放0.8的环绕双盾；有元素学派在双盾外显示该包原始护罩色版，不改写供应商粒子颜色/材质。下文 BuffLoop 单一蓝色罩及更早的旗帜染色方案均为历史记录。

色版均位于 `/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/`：火焰→`P_Shield_01_01` 红，冰冷→`02` 蓝，圣光→`03` 金，毒素→`04` 绿，雷电与暗影→`05` 紫。已在真实渲染PIE预览五种颜色；雷电/暗影当前旗帜同属紫色系，共用供应商紫色版，不另造第六种颜色。护罩缩放2.5、偏移Z=-114cm，沿用此前本包全身护盾适配；双盾缩放仍0.8。显式配置脚本 `Scripts/configure_guard_layers.py` 重跑会覆盖这些映射和尺寸。

配置入口为 `DA_Guard > Guard > Visual > GuardSchoolEffects`（学派→原始 Cascade 粒子）。取值使用施放时学派快照，施放后换装不更换本次护罩。该映射中有效资源优先于兼容字段 `GuardShellNiagara`；正式配置清空后者，因此缺少映射时只有环绕盾。`GuardShellOffset/Scale` 控制护罩位置与大小，`GuardOrbitOffset/Scale` 控制双盾；DA覆盖C++默认值，无运行时装备尺寸覆盖。护罩复用 ASC 的 SkillActiveEffects 生命周期，刷新前销毁旧组件，破盾、到期、死亡及ASC清理时一并清除。材质和发射器使用原包配置，护盾容量/护甲/抗性计算不变。

## 当前技能4外观修订（2026-11-26）

用户要求环绕盾缩小、元素罩使用素材包原始素材，撤销下文旧版旗帜染色方案。`DA_Guard.GuardOrbitScale` 从 `(1.2,1.2,1.2)` 改为 `(0.8,0.8,0.8)`，整体尺寸及环绕距离为旧版的三分之二。环绕盾仍使用现有两盾副本。

`GuardShellNiagara` 直接引用 `/Game/Asset/BuffLoop/NS/Vfx_DiamondShield`，保留供应商原始材质、颜色及发射器；`GuardShellColorParameter=None`，不绑定学派旗帜颜色。六学派共用此原包罩体，无学派只显示两面环绕盾；这不是六套独立元素素材。原包文件不保存、不改色，旧 `NS_Guard_ElementShell` 不再被该技能引用，保留文件。罩体缩放仍为1.15，偏移为0。配置入口仍为 `Scripts/configure_guard_layers.py`，重跑也不再制作染色罩。保存使用编辑器工具 `SaveGuardVisualDefaults`，先 FullyLoad/ResetLoaders 释放该包的 Windows 文件句柄，再由 UPackage 正常保存，解决本轮自身加载器导致的错误32。当前验证结果见 `Docs/Progress.md` 对应修订记录。

用户提供 Protection FX 与 Buff and Debuff VFX（选用 UE5.2 原包）。压缩包路径、SHA256 见 [来源记录](NeutralVFXSources.json)。原包未包含独立许可文件，保留原始下载来源，不推断作者或许可条款。

## 编辑器入口

- `/Game/Asset/ProtectionFX/Maps/Overview`：护盾素材演示地图。
- `/Game/Asset/BuffLoop/Demo/OverView_DemoScene`：Buff/Debuff 演示地图。
- 单个特效分别位于 `ProtectionFX/FX`、`BuffLoop/NS`。

以 UE5.8 临时工程加载原目录，使用 AssetTools 重命名并保存引用，再用引擎迁移 API 导入 Umbra。保留包内层级，没有覆盖既有目录、导入源项目 Config 或替换技能配置。迁入263个资产，临时工程全部加载，硬引用缺失0，旧根目录依赖0。完整审计在 `Saved/NeutralPacks/audit.json`；迁移报告在 `result.json`。原目录重定向留在临时工程，未迁入正式目录。

## 验证边界

实际效果预览截图位于 `Saved/NeutralPacks/Preview`，仅临时PIE生成，不保存地图。未进行全素材逐项视觉验收、性能测试、Cook/打包或多人验证。无C++改动，不需要构建。BuffLoop 的 GpuVolumetricPoison 在加载时有枚举引脚警告，该效果不列入本次无元素候选。

## 实际预览后的选择

- 技能4首选 `/Game/Asset/BuffLoop/NS/Vfx_DiamondShield`：完整多边形罩体，适合表示持续护盾池。原色蓝色；配置前需要派生白色版本、抬高中心并匹配角色体积。ProtectionFX 的 `NS_Shield_Pristine` 可作施放瞬间的盾牌提示，原样不适合替代持续罩体。
- 技能6首选 `/Game/Asset/BuffLoop/NS/Vfx_BraveryRing`：清晰环形增益，没有显著火焰/雷电形态。原色金色；配置前需要派生白色版本。
- 8个候选实际PIE预览，每项截取1.5秒与3秒两帧。截图为原素材、临时位置和比例，不代表完成技能挂点/颜色/生命周期接入。初次筛选时两项均未写入技能定义。后续用户已确认战意：现已通过独立白色副本接入开启冲击波＋勇气环，见 [SchoolBuffRevision](SchoolBuffRevision.md)。护盾仍未配置。

正式项目复核：263资产均加载成功，缺失硬引用0、旧根目录依赖0；报告 `Saved/NeutralPacks/project-validation.json`。

## 技能4分层方案（用户确认）

用户改选环绕盾：无学派只显示环绕盾；有学派在同一环绕盾外叠加对应学派颜色的元素护罩。旧“默认完整罩体”建议不再适用。

`DA_Guard > Guard > Visual` 的 GuardOrbitNiagara / GuardShellNiagara 分别控制两层，Offset / Scale 分别调整位置和体积，GuardShellColorParameter 指向实际 Niagara 用户颜色参数。C++使用施放快照选择护罩，颜色优先来自学派旗帜数据资产。层的存在与护盾池绑定，重放替换、到期/破裂/清除移除两层。此变更不改盾值/护甲/抗性公式。最终使用用户明确指定的 `ProtectionFX/FX/NS_DoubleShields` 两面实体盾，派生为 `/Game/Skills/Greystone/FX/NS_Guard_DoubleShields`，保留原盾材质，关闭额外光点。护罩派生为 `NS_Guard_ElementShell`，用户参数 `User.GuardColor` 绑定旗帜 EmblemColor；`User.GuardLifetime` 使用技能持续时间+0.5秒，避免延长寿命导致渐显过慢。两层的实际销毁仍由护盾池生命周期控制。


最终验证：Win64 Development UmbraEditor 构建通过。真实PIE无学派及六学派共7案例通过：无学派仅1个环绕层、所有学派1环绕+1护罩，护盾/护甲数值未变，持续4秒仍有粒子，到期全部销毁。截图与报告在 `Saved/GuardLayersPIE`；已人工检查两面实体盾清晰可见及学派罩叠加。初次视觉检查发现渐显过慢，修正生命周期绑定后复测通过。网络/中途加入、实际受击破盾、死亡时视觉及打包未在本轮实测。

人工配置：`/Game/Skills/Greystone/DA_Guard` 的 Guard/Visual。显式重建脚本 `Scripts/configure_guard_layers.py` 会重设本轮素材引用和偏移/比例，不要在人工修改后无意重跑。旧三盾派生素材 `NS_Guard_OrbitShields` 未被技能引用，不是当前选定版本。

自动化回归 `Umbra.Skills.SchoolBuffGrowth` 最终 Success，报告 `Saved/GuardLayersTests`。
