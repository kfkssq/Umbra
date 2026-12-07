# 敌人异常状态表现

2026-11-30 用户审核通过头顶图标方案；身体燃烧需实机候选审核后正式绑定。

## 实现与配置

- 状态真值仍来自 GAS `State.Burning/Frozen/Poisoned`，不由 UI 推断伤害或另计时。`UUmbraEnemyHealthBar` 现有监听同步刷新头顶图标，敌人死亡隐藏整个血条。
- `/Game/UI/Enemy/WBP_EnemyHealthBar_01` 使用现有 fantasy_gui_4 火焰 `textures/icons/items/fg4_icons_fire`、雪花 `textures/icons/silver/fg4_iconsSilver_snow`、水滴 `sources/png/icons/flat/fg4_iconsFlat_drop_result`。橙/冰蓝/绿色，22px 容器、4px 间距、距血条6px，深色底片；可在 Designer 调整。固定预留28px避免状态切换导致血条跳动。没有新增第三方素材。
- `OverheadStatuses` 下 `OverheadBurning/OverheadFrozen/OverheadPoisoned` 为 C++ 显隐契约；无状态 Collapsed，整个血条 HitTestInvisible，不截获鼠标。顶部详细信息面板保持原入口。
- 毒雾沿用 `/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison`，绑定旧敌人、新骑士基类及普通/精英骑士、骷髅四个派生类。相对Z为负胶囊未缩放半高，随Actor缩放。未修改供应商毒雾参数。冻结保留 `BP_FrozenPresentation`。
- 参数顺序：C++默认 → 蓝图组件默认/派生覆盖；显式 `Scripts/configure_enemy_status_presentation.py` 重设上述毒雾引用与偏移。图标布局仅首次创建，已有 `OverheadStatuses` 时不覆盖Designer修改。重新执行旧 `configure_enemy_toughness.py` 会重建血条并移除图标行，需再执行本脚本。
- 燃烧候选 `/Game/Combat/Elements/NS_BurningStatus_Preview` 是 `SlashTrailElemental/Niagara/Aura/NS_AuraFX_Fire` 的项目副本，未绑定正式敌人。`ConfigureBurningStatusPreview` 将候选现有Loop Duration/Lifetime浮点输入设为60秒、发射器设为局部空间；仅用于短时视觉审核，不代表无限刷新或性能验收。`preview_burning_status.py` 在不保存的内存蓝图默认值中临时绑定，测试状态12秒、预览缩放(.8,.8,3)，在0.7/4/8秒截取骑士和骷髅画面。独立候选保存，敌人蓝图和地图不保存。正式接入需审核后分离毒/火的缩放参数，避免共享EffectScale影响毒雾；不得将候选存在等同于持续燃烧功能已完成。

## 验证入口

`Scripts/smoke_enemy_status_presentation.py`：四类实际蓝图敌人，走真实 `UmbraDamage::Apply` 的冰/火/毒命中；验证护盾/坚韧门控、破条当击、图标共存、毒雾单实例刷新、独立到期、毒火消耗和死亡清理。确定性测试会仅在PIE修改目标属性，不保存地图。不等同于两个玩家角色所有技能的逐项验收。

证据目录 `Saved/StatusImplementation`。完整构建通过（`Build.log`），配置保存通过（`ConfigureRetry.log`）；首次配置因文件占用失败，后续重试通过。四类敌人真实GAS渲染PIE全部通过（`pie.json`、`PIEVerified.log`），已查看骑士多状态截图，头顶图标、冻结和毒雾可见。测试最初未给普通敌人设置MaxToughness，夹具修正后通过；错误启动参数运行不计验收。日志包含既有启动Condition failed、Niagara和原厂动画警告，不宣称日志无错误。多人、Cook/打包、多敌人GPU性能、两角色所有技能逐项施放尚未验证。

燃烧候选预览（同日）：骑士/骷髅0.7、4、8秒均记录一个活动组件，已查看实际截图。候选仍以脚部火焰/向上火星为主，未达到概念图分布式贴身火苗的形态，作为待审候选而非最终验收。证据 `Saved/StatusImplementation/FirePreview`、`FirePreviewBody.log`。截图中骑士红色轮廓为鼠标悬停高亮，不是燃烧效果。需用户审核方向后继续调优；正式蓝图不绑定候选。

## 2026-11-30 燃烧候选重选（待用户审核）

用户否定 NS_AuraFX_Fire 派生的脚部火星方案，不再作为正式燃烧候选。下一阶段先审核真实火焰序列素材，再制作身体表面发射；本轮未修改任何游戏资产。

UE只读回读现有 ProjectileHitVFX/_GenericSource/Material/MI 下三套原材质：MI_Vfx_FlipBook_Stamp_FireFlame_88（Stamp纹理2048×2048、8列8行）、MI_Vfx_FlipBook_Stamp_FireBurn_84（1024×512、8列4行）、MI_Vfx_FlipBookp_Stamp_FireFury_88（2048×2048、8列8行）。原纹理分别为同包 Texture/T_Vfx_Stamp_FireFlame_88、T_Vfx_Stamp_FireBurn_84、T_Vfx_Stamp_FireFury_88。均为既有导入资源，不新增供应商内容，不改变来源或授权范围。

证据 Saved/BurningMaterialReview/materials.json；UE导出TGA后制作逐帧GIF用于原图质感审核，12.5fps为查看速度，不复现材质Speed/strength及场景色调映射，也不代表已实现的身体燃烧效果。推荐先审FireBurn细长火苗，FireFlame/FireFury分别作为较宽/较旺备选。等用户审核后才进行候选身体发射制作和参数调整。无需C++构建；未运行身体附着PIE。

## FireBurn 身体候选（用户已选择素材，最终形态待审）

用户选定 ProjectileHitVFX 的 `T_Vfx_Stamp_FireBurn_84`。独立候选为 `/Game/Combat/Elements/M_FireBurn_BodyPreview` 与 `NS_FireBurn_BodyPreview`，不再使用此前被否定的 NS_AuraFX_Fire 派生候选，也未绑定正式敌人。

- `configure_fireburn_body_preview.py` 通过UE创建材质：8列4行，ParticleRelativeTime播放32帧，前12%淡入、65%后淡出，2倍亮度，Additive。与原素材共用原贴图，不修改第三方材质或贴图。
- `UUmbraBurningPreviewLibrary` 从引擎Fountain复制独立CPU发射器，只作预览支架：局部空间、向上速度20–32cm/s、寿命0.8秒、每秒5粒、半径5cm、30cm正向sprite；关闭重力与随机旋转。使用引擎模板模块，不沿用喷泉视觉。
- `preview_fireburn_body.py` 在不保存的PIE内，以真实火伤持续刷新燃烧，八个骨骼附着点覆盖胸背、双上臂、前臂和小腿。预览脚本更新位置并向相机侧外移7cm以评估覆盖范围；这是骨骼附着预览，并非已经完成的网格三角面采样。正式接入前需审核并替换预览驱动，不能把Python脚本作为游戏运行逻辑。
- 预览在第3秒请求倒地，停止刷新后按真实状态到期停止发射，再等待粒子消散并销毁。正式敌人Blueprint及地图不保存。
- 完整构建已通过；首轮两种骨架的附着、真实状态刷新/到期及粒子结束检查通过，但截图未输出，不计视觉验收。截图入口修正后结果待补。未验证多人、性能、Cook、完整技能逐项施放或正式运行时绑定。
# Current burning integration — 2026-11-30

Approved Perfect Fire upper body + feet is now bound to the four Knight/Skeleton normal/elite BPs through `UUmbraEnemyStatusComponent::BurningAttachments`; it is no longer only a temporary preview. Assets and per-bone tuning live in BP defaults; C++ observes GAS lifecycle and cleans components. A configured array overrides the legacy single BurningEffect. See [binding, tuning and validation](PerfectFireImport.md#approved-production-binding--2026-11-30) and [elemental reaction review](ElementalReactionReview.md). Four-variant no-screenshot PIE lifecycle checks passed; animation appearance, network replication and crowd GPU cost remain unvalidated.
