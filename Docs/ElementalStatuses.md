# 元素异常状态（实施中）

2026-11-26 用户确认：冰霜→冻结、火焰→燃烧、毒素→中毒；魔法耐受为空才附加。燃烧和中毒复用现有元素周期附伤，不增加第二套 DOT。特效优先 BuffLoop，具体资产先提供截图再由用户选择。

## 规则与配置

- `UmbraDamage::Apply` 标记直接命中；`UUmbraAttributeSet` 先结算护盾、生命、耐受，再调用敌人 `Statuses` 组件。因此打空耐受的当次命中可触发，恢复到正值后不能再附加。
- 使用已结算的 Fire/Cold/Poison 分量判断；周期附伤使用首次命中的已采样施法快照，不在 tick 重复触发。零分量不附加；完全护盾吸收、致死、零伤害、反伤和独立周期 tick 不附加或刷新。
- 三种独立持续 GE 各自最多一层、刷新时长，可以共存。`State.Frozen`、`State.Burning`、`State.Poisoned` 是 UI 与特效共同的状态来源。
- `AUmbraEnemyCharacter.Statuses` 的 `FrozenDuration/BurningDuration/PoisonedDuration` 单位秒，C++ 原型默认均为 3，敌人 BP 组件默认覆盖；0 关闭。旧技能 `BurningDuration` 已不驱动新的敌人状态路径。
- 冻结取消正在执行的能力与位移控制，停止导航、禁用移动、暂停骨骼动画；冻结期间不能开始敌人攻击、受击动画或新的拉拽/击倒/击飞。解冻恢复原移动模式与动画暂停标志；死亡不会恢复移动。
- 耐受恢复不立即移除已有状态，状态按自身 GE 时长结束。死亡、敌人防御重置清除三个状态。
- `FrozenEffect/BurningEffect/PoisonedEffect` 由敌人 BP 组件配置 Niagara 引用；空值不生成特效。`EffectOffset` 为相对胶囊原点厘米偏移，`EffectScale` 为相对缩放。状态结束或 Actor EndPlay 销毁组件；独立服务器不生成视觉特效。
- `UUmbraEnemyTargetPanel` 使用现有 `W_Buff`、`W_Buff_0`、`W_Buff_1` 显示燃烧、冻结、中毒；图标取 WBP 类默认的 BurningIcon/FrozenIcon/PoisonedIcon。未选择图标时不展示供应商示例图片。

## 资产决策与验证

2026-11-26 后续用户决定：中毒使用原路径 `/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison`，冻结/燃烧特效暂不接入。该决定只限制特效绑定，保留既有三状态逻辑。

- 首轮仅补回 131 处脚本引用仍不能产生毒雾。最终通过 UE 在启用 NiagaraFluids 的环境中重新读取原始包，恢复导入时丢失的流体数据及依赖，再用 UE 对象复制/保存写入原路径；自定义模块引用重定向到现有 `/Game/Asset/BuffLoop`。保留 `SelectedScriptVersion`，避免把旧模块强行切换到最新签名；颜色、密度等美术参数不主动改写。最终编译结果 `Valid=1 Ready=1`。
- `BP_Enemy_Melee_01` 的原生 `Statuses` 组件默认值：`PoisonedEffect` 指向以上毒雾；`FrozenEffect/BurningEffect=None`。蓝图组件默认值覆盖 C++ 空引用；显式重跑 `Scripts/configure_poison_status_vfx.py` 会恢复此选择。
- 原资产来自 [NeutralVFXSources](NeutralVFXSources.json)，未添加第三方资源。修复前 SHA-256 为 `93DB18FEBDC334384C8749C64F0E05F513D4FE9C80EF30B7B0BBD8D511E9943F`；修复后为 `65E934A5E2F39C5379893B1C8D05F0605E0316E0E6ABD53D408BA6A54AF5A1F7`。原文件备份在 `Saved/PoisonStatus/Before`。资产全部由编辑器保存，Git LFS 属性已确认。
- 首轮 PIE 组件/UI 检查通过，但截图暴露丢失材质导致 WorldGrid 方盒，不能作为视觉验收。已从原始 BuffLoop.rar 核对并恢复 NiagaraFluids 的 `MI_RayMarch_Fire_Ramps`、`MI_DebugVolumeSlice` 和 `M_SolidParticle` 原依赖；未替换所选效果。保存脚本需使用实际编辑器或 `-AllowCommandletRendering`，无渲染命令行无法确认 GPU Ready。
- `EffectOffset.Z` 在敌人蓝图配置为负胶囊半高，将素材原点落到脚下；保留源 `User.SourceOffset=(0,0,100)` 和缩放 1。新状态仍默认 3 秒，不因特效另加 DOT。
- `configure_poison_status_vfx.py` 默认仅更新绑定及偏移。一次性原包修复需要 `-RepairPoisonFromArchive`，校验来源压缩包 SHA-256 和初始损坏资产 SHA-256；已修复或用户编辑过的资产拒绝覆盖。修复需新命令行编辑器及 `-AllowCommandletRendering`。开发中重复恢复曾导致 UE 命令行进程崩溃（`configure-final.log`），未覆盖已成功保存的资产；当前日常配置不再重复恢复。
- 本轮完整构建成功；原包恢复保存日志 `Saved/PoisonStatus/configure-original.log`，最终蓝图配置 `bind-final.log`。最终实际渲染 PIE 十项检查通过（`pie.json`、`pie-final.log`）：读盘引用、其他特效空值、脚部原点、无状态无特效、标签生成单个组件、持续五秒、图标显示及移除后组件/图标清理。资产不再依赖临时 `/Game/BuffLoop` 路径；已查看 1.7 秒与五秒毒雾截图和清除截图，确认绿色体积毒雾可见。五秒持续标签用于检查刷新后持续表现；通常状态时长仍为三秒。
- 本次 PIE 通过 GAS 标签事件驱动，不替代此前真实伤害门控自动化。未验证移动跟随观感、多人同步、Cook/打包及多敌人 GPU 性能；原包 192 体积网格分辨率未进行性能调优。日志仍有既有启动 Condition failed、Niagara 枚举/Zero attributes 警告，不宣称全日志无错误。

以下为此前候选预览记录，当前绑定以上述用户决定为准。

- 截图入口：`Scripts/preview_elemental_status_candidates.py`。仅临时 PIE 生成候选，不保存敌人或材质资产。
- 中毒候选：BuffLoop `Vfx_VenomCurse`、`Vfx_GpuVolumetricPoison`。
- 冰火候选：SlashTrailElemental 的 `NS_AuraFX_Ice`、`NS_AuraFX_Fire`。这是候选光环，不代表已验收的冰封造型。
- 图标候选：保留 `fg4_icons_fire`，新增 `fg4_iconsSilver_snow`、毒素学派 `sources/png/icons/flat/fg4_iconsFlat_drop_result`（用户已指定）。尚未获得具体资产选择，不绑定默认值。
- 中毒液滴已通过 `configure_elemental_status_icons.py` 在编辑器保存到 WBP；冻结新增图标尚未绑定。
- 实际预览：VenomCurse 为紫红粒子；GpuVolumetricPoison 的流体接口/模块签名报错，未渲染，不能作为直接可用候选。Ice/Fire Aura 在早期可看到稀疏冰点/火星，5 秒截图已不可见，不适合未经改造直接充当持续状态。截图在 `Saved/ElementalStatusCandidates`，参数审计为同目录 `parameters.txt`；原供应商特效资产未保存修改。
- 此前 UE5.8.2 UmbraEditor Win64 Development 完整构建成功；`Umbra.Combat.ElementalStatuses` 1/1 成功（Saved/ElementalStatusTests.log），覆盖门控、当次破条、共存、独立刷新到期、重置、护盾、反伤、零伤害与死亡。中毒绑定后的验收见上方本轮记录；冻结/燃烧尚无选定的特效，三状态同屏布局与客户端同步仍待验证。

## 2026-11-27 毒雾持续累积修复

- 原因：状态组件每种状态只持有一个 Niagara 组件，刷新不重复生成，移除会销毁；问题位于所选体积烟雾资产。原配置持续注入，ParticleScatterSource 的 Density/Temperature Mult 均为 30，实例控制 Density/Temperature Buoyancy 均为 1.7。旧五秒截图已经出现高于角色的浓烟柱；此前“可见”检查不足以验收持续状态的稳定形态。
- 修复参数位于 `/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison` 的 Niagara 模块：Density/Temperature Mult 改为 3；Density/Temperature Buoyancy 改为 0；Density/Temperature/Velocity Dissipation 分别为 8/4/2（Niagara 模块原生参数单位）。保持原材质、颜色、源位置和状态时长。首轮仅改控制模块仍会扩大；最终在活动求解器 `DissipateFloat`（密度）、`DissipateFloat001`（温度）、`DissipateVector`（速度）的 `DissipationRate` 入口显式设置 3，覆盖旧 `Emitter.Grid3D_GAS_CONTROLS_SPAWN.*Dissipation` 链接。因此有效消散以求解器入口为准，控制模块同名参数不再驱动这三个入口。无运行时参数覆盖，敌人 BP 继续只配置资产引用、偏移和缩放。
- `Scripts/tune_poison_status_volume.py` 显式执行参数迁移，由 `TunePoisonStatusVolume` 修改该资产内脚本的 rapid-iteration 参数并编译，再通过 UE 保存；不修改引擎模块资产。日常绑定脚本不重置这些调参；显式重跑调参脚本会覆盖上述七个控制/注入参数及三个求解器入口。
- 修复前备份：`Saved/PoisonStatus/AccumulationFix/Before.uasset`。修复后 SHA-256：`6DBB7EDD1A141EE70BE208F9B3278A587320B3CDEFD707660A708445A53BF43B`；Git LFS 属性确认。
- 验证入口：`Scripts/smoke_poison_status_volume.py`，持续标签 40 秒，在 1.7/5/10/20/30/40 秒截图，检查单组件、非零标签计数变动复用、图标及清理。真实伤害/时长门控沿用现有实现，不将标签测试等同于伤害回归测试。

- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development 完整构建成功；最终资产保存 `tune-complete.log` 为 0 error(s)、2 个既有 Python 暴露命名警告，Niagara `Valid=1 Ready=1`。`pie-final.log` / `pie.json` 的 11 项检查通过；已人工查看 20 秒和 40 秒截图，烟团局限在角色周围，大小稳定，不再形成上升烟柱；清理截图确认毒雾和图标均消失。证据均在 `Saved/PoisonStatus/AccumulationFix`。
- 首轮控制参数调节虽通过组件生命周期检查，烟团仍扩大，因此未作为最终视觉验收；以最终显式求解器输入和 40 秒截图为准。最终保存前的三次失败是其他敌人 PIE 测试持有同一资产文件，等待其正常退出后保存成功。
- 未验证：移动跟随、真实伤害刷新回归、多人、打包和多敌人 GPU 性能。本轮不修改状态规则。日志仍有既有 Niagara Zero attributes、输入/动画及启动警告，不宣称全日志无错误。
# 2026-11-30 后续修订

冰冻现授予既有易伤标签；玩家直接冰火命中可互相解除旧状态并触发 1 秒眩晕，解除一击享受易伤且不立即进入相反状态。直伤技能的火毒状态新增按已解析技能 AP 系数分摊的持续伤害，已有 Periodic 载荷不重复追加。配置、兼容边界和临时视觉审核见 [ElementalStatusRevision](ElementalStatusRevision.md)。本页其余内容为历史基线。


## 2026-12-01 静止毒云再次反馈：诊断结果，尚未调参

用户反馈敌人静止时毒云不断变浓/变大。只读资产核对：当前毒雾 SHA-256 仍为 `6DBB7EDD1A141EE70BE208F9B3278A587320B3CDEFD707660A708445A53BF43B`，与历史消散修订相同。Greystone 四个攻击技能的六学派 HitEffect 全为空，BattleFocus 没有 EnchantmentDamage 条目；未发现该路径每次命中额外生成毒云。

本轮匹配 UE 5.8 的渲染 PIE 持续中毒测试：40 秒内同一个 NiagaraComponent_0，非零标签计数变化复用组件，解除标签后组件销毁且图标隐藏；10 项检查通过。仅在 5 秒和 30 秒留两张诊断图，没有连续截图。两张图均出现浓厚的绿色烟团，大小基本稳定，本轮不能确认“无限累积”，也不能把生命周期通过等同于视觉问题解决。证据：Saved/PoisonStatus/CurrentAudit/pie.json、poison_5.0.png、poison_30.0.png；日志 Saved/PoisonStatusCurrent.log。未验证多敌人、真实伤害连续刷新或所有派生敌人；存在既有 Niagara Zero attributes 警告。

待用户视觉审核的方案：复制现有 BuffLoop 毒雾到功能预览目录，不覆盖原包；预览尝试注入 Density/Temperature Mult 从 3 降到 0.6，三个活动 DissipationRate 从 3 增至 6，保持现有颜色、材质、绑定位置及游戏规则。上述数值是试调起点，不是已验证结论；先核对实际编译的求解器输入再比较长期稳定形态。尚未修改或保存视觉资产，必须遵守用户先审方案再进行的要求。
