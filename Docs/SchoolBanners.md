# 技能树学派旗帜

## 2026-11-30 彩绘圣徽（当前）

用户确认中世纪手抄本彩绘方向并授权配置。六学派分别为朱红圣焰祭盏、冰蓝六棱圣印、紫色雷霆、赭金人面日轮圣剑、橄榄绿蛇绕毒杯、灰紫日蚀新月。采用内置 image_gen 从批准对照图逐枚提取透明版本，保留绘画笔触；不是金属浮雕或刺绣。独立提取存在生成式重绘，不宣称与对照图逐像素相同。

- 原图、批准图、提示词与 SHA256：`SourceArt/SchoolEmblemsPainted/` 的 `ApprovedBoard.png`、六张 `T_Emblem_*.png`、`prompts.json`、`manifest.json`。原始生成 RGBA 1254×1254，Alpha 范围 0–255；未用脚本重绘或抠色。
- UE 资源：`/Game/UI/SchoolEmblemsPainted/T_Emblem_{Fire,Cold,Lightning,Radiant,Poison,Shadow}`。UI 压缩、sRGB、Clamp、NeverStream。原始PNG不变，UE构建时等比重采样至512×512，SimpleAverage mip与三线性过滤避免1254原图缩到约50像素时的颗粒感。PNG/uasset 均命中 Git LFS。
- 唯一配置入口仍为 `/Game/UI/Skills/DA_SchoolBannerStyles → Schools`。本次覆盖 Emblem、UseOriginalEmblemColors=true、EmblemOpacity=1、EmblemSize=240×240（1024设计空间像素）。EmblemOffset 与全部旗布参数保留。
- `FUmbraBannerStyle.bUseOriginalEmblemColors` 默认 false，旧资源保持原行为。true 时 `UUmbraSchoolBanner` 的 Image 使用白色 tint 显示纹理原色；EmblemColor 继续保留学派强调色，尤其保留 `UmbraSchoolStyle` 对雷电颜色的读取，避免 HUD/伤害数字变白。
- `Scripts/configure_painted_school_emblems.py` 仅导入六纹理并修改样式，不重建 Widget 或修改技能。首次运行保存 `Saved/SchoolEmblemsPainted/before.json`；带 `-RestorePaintedEmblems` 在编辑器内恢复此前样式，保留新旧纹理。历史 `configure_dynamic_school_banner.py` 是旧方案初始化器，重跑会覆盖本配置，之后需显式重施当前脚本。
- 验证入口 `Scripts/smoke_painted_school_emblems.py`：独立启动回读保存资产，再复用六学派装备事件、技能切换、MID复用及卸装中性回退 PIE，额外检查 Image 白色 tint、原色纹理引用和不透明度。当前运行结果以 `Saved/SchoolEmblemsPainted` 报告为准，历史结果不算本次验证。
- 本次验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；最终导入 `Import-filtered.log` 退出0，独立启动 `readback.json` 与 `pie.json` 均 passed。六学派真实装备事件刷新、纹理/白色 tint/不透明度、六技能学派一致性、MID复用、卸装与菜单生命周期检查通过；`all_schools_pie.png` 是实际PIE截图裁切拼图，已目视检查。最终 `PIE-filtered.log` 正常关闭，无Python错误、Ensure或材质错误。首次验证脚本使用不存在的Image getter失败，改用属性读取后重新完整通过。
- 未验证：打包、多客户端、不同DPI/分辨率与实体鼠标操作。没有修改技能icon；本次仅六学派旗帜纹章配置及其原色显示支持。

下面记录旧版纹章与母版的实现历史；母版和旗布材质仍沿用。

2026-11-25：当前方案采用用户新提供的 `C:/Users/kfkssq/Pictures/5e49c82e_0_0.png` 作为唯一共用母版，替代此前七张彩色旗帜切换器。旧原件与历史导入资产保留，但不再用于当前技能树。母版原始字节及 Alpha 未修改；来源哈希见 `SourceAssets/SchoolBannerMaster/source.json`。原作者及许可未提供，未把用户提供文件表述为第三方授权证明。

## 编辑入口与数据边界

- `/Game/UI/Skills/WBP_SkillTree`：左栏 `SchoolBanner` 实例；保留原有技能点、缩放和重置控件，原有42个技能节点不变。
- `/Game/UI/Skills/WBP_SchoolBanner`：ScaleBox 等比缩放1024×1024设计空间，Overlay 分别承载旗帜和纹章。调整实例大小不会拉伸纹理。纹章位置默认相对中心偏移 `(0,-25)`，大小190×190，单位为母版像素。
- `/Game/UI/Skills/DA_SchoolBannerStyles`：六个项目现有学派的 ClothTint、TintStrength、ClothBrightness、ClothContrast、Emblem、EmblemColor、EmblemSize、EmblemOffset、EmblemOpacity；这是旗帜风格的统一配置源。运行时没有另一个硬编码配色表。导入脚本给出初始默认值，重新运行配置脚本会重置该资产的风格值。
- 元素为 Fire、Cold、Lightning、Radiant、Poison、Shadow；不新增 Nature。分别复用 Fantasy GUI 4 的 fire、snow、energy、star、drop、emblemSkull。星形与液滴是现有抽象图标，未另找专用光辉/毒素徽章。纹章独立着色，不发光、不烘焙。
- 角色当前技能槽的 ResolveEquipmentSlot → Equipment.ReadSchool，保持与现有技能栏一致的 Guard/BattleFocus 中性展示约定。刷新仅发生在 SelectNode、NativeConstruct 和 OnEquipmentChanged，销毁时解绑。旗帜没有 Tick 或定时器轮询。现有技能树 Tick 仍只负责布局和视图导航。
- 每个旗帜实例复用一个 UMaterialInstanceDynamic；未附魔/无配置时 TintStrength=0，隐藏纹章，完整恢复母版颜色。没有修改学派判定、装备附魔、GAS、技能等级、升级或伤害规则。

## 纹理与材质

有效旗帜纹理只有 `/Game/Asset/SchoolBannerMaster/T_Banner_Base`、`T_Banner_ClothMask` 两张。源 PNG 位于 `SourceAssets/SchoolBannerMaster`。母版 UI RGBA、sRGB开启；遮罩单通道 Grayscale 无块压缩、sRGB关闭，材质使用 Linear Grayscale 采样；两张均无 mip、双线性过滤、Clamp、NeverStream。

`Scripts/prepare_school_banner.py` 使用 Pillow/NumPy 对批准母版进行4倍超采样轮廓遮罩：主体和两侧布带为白，金属杆、窄金线、流苏和透明区为黑。仅产生遮罩，不重绘旗帜。以 `mask_overlay.png` 检查局部覆盖；`mask_checks.json` 检查杆、金线、流苏采样点、Alpha和遮罩外颜色不变。

`/Game/UI/Skills/M_SchoolBanner` 为 UI / Translucent 材质。参数为 BannerTexture、ClothMask、ClothTint、TintStrength、ClothBrightness、ClothContrast。在线性空间计算 `L = dot(Base.rgb, (0.2126,0.7152,0.0722))`，`Shade = pow(max(L/0.25,0.0001),max(Contrast,0.1))*Brightness`，再以 `Mask*Strength` 混合原图与 `saturate(Tint*Shade)`。0.25是母版布料亮度参考，Brightness负责风格微调。输出 Alpha 始终取原图，遮罩外颜色原样保留。不把棕色 RGB 与目标色相乘，不整体 Tint。

## 文件与验证

- 新增运行时 UI：`Source/Umbra/UI/UmbraSchoolBanner.h/.cpp`；接入：`UmbraSkillTreeView.h/.cpp`。
- 编辑器创建/保存：`Source/UmbraEditorTools/UmbraSkillEditorLibrary.h`、`UmbraServiceUIAuthoring.cpp` 的 ConfigureSchoolBanner / SaveAuthoredWidget。替换旧控件后清理失效GUID，不改变其他控件绑定。
- 工程脚本：`prepare_school_banner.py`、`configure_dynamic_school_banner.py`、`preview_school_banner.py`、`smoke_dynamic_school_banner.py`。
- 新增资源：两张旗帜纹理、M_SchoolBanner、DA_SchoolBannerStyles、WBP_SchoolBanner；修改资源：WBP_SkillTree。
- UE5.8.2 UmbraEditor Win64 Development 完整构建通过。最终编辑器/PIE报告及截图：`Saved/SchoolBannerDynamic`。离线组合预览是与材质相同公式的参考，实际游戏效果以 `pie_*.png` 为准。
- 未验证打包、多客户端及实际硬件鼠标操作；测试只验证已有规则的读取和界面呈现，不声称实现了技能升级。
- 最终验证：`assets.json`、`pie.json` 均 passed；六学派装备事件同步刷新、六技能切换与现有 HUD 学派结果一致、卸装立即恢复中性、MID 身份在切换和菜单生命周期中保持不变。最终 `FinalEditor.log` 无本脚本 Python 异常、UMG Ensure 或材质编译失败。已目视检查实际火焰、光辉页面及六学派组合。初次替换旧控件的失效 GUID 已清理并重新保存验证。新资源 LFS 属性已确认。

